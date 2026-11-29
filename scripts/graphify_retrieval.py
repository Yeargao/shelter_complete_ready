"""Bounded Graphify-first retrieval. Offline, standard library only.

Never emit graph.json to the caller. Git's blob manifest verifies the indexed
source; a dirty source worktree is deliberately not called fresh.
"""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path, PurePosixPath

SOURCE_ROOTS = ("backend/", "frontend/src/", "frontend/tests/", "tests/", "scripts/", "stage2_training/", ".github/workflows/")
EXTRA_FILES = {"frontend/package.json", "frontend/package-lock.json", "backend/requirements.txt",
               "frontend/tsconfig.json", "frontend/vite.config.ts", "vercel.json"}
EXTENSIONS = {".py", ".ts", ".tsx", ".js", ".jsx", ".sql", ".css", ".ps1", ".sh", ".yml", ".yaml", ".json"}
EXCLUDED = {"node_modules", "dist", "build", "outputs", "inputs", "__pycache__", "vendor", "graphify-out"}

def eligible(name):
    p = PurePosixPath(name)
    if name not in EXTRA_FILES and (not name.startswith(SOURCE_ROOTS) or p.suffix.lower() not in EXTENSIONS - {".json"}):
        return False
    return not any((part.lower().startswith((".", "secret", "credential")) and part != ".github")
                   or part.lower() in EXCLUDED for part in p.parts)

def git(*args):
    return subprocess.check_output(["git", *args])

def manifest(revision):
    rows = {}
    for entry in git("ls-tree", "-r", "-z", revision).split(b"\0"):
        if not entry:
            continue
        info, raw_name = entry.split(b"\t", 1)
        mode, kind, sha = info.decode("ascii").split()
        name = raw_name.decode("utf-8")
        if eligible(name):
            # Symlinks and submodules are not valid source blobs to extract.
            if kind != "blob" or mode not in ("100644", "100755"):
                raise ValueError("Unsupported indexed file mode: " + name)
            rows[name] = sha
    return rows

def fingerprint(rows):
    return hashlib.sha256(json.dumps(rows, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()

def dirty_sources():
    names = set()
    for args in (("diff", "--name-only", "-z", "HEAD"), ("ls-files", "--others", "--exclude-standard", "-z")):
        names.update(n for n in git(*args).decode("utf-8").split("\0") if n and eligible(n))
    return sorted(names)

def verify(index, revision="HEAD", check_worktree=True, check_graph=False):
    meta = json.loads((index / "metadata.json").read_text(encoding="utf-8"))
    sha = git("rev-parse", "--verify", revision + "^{commit}").decode().strip()
    actual = manifest(sha)
    expected = meta.get("source_fingerprint")
    if expected is None:
        # Legacy metadata lacked a manifest. Never guess if the source is unavailable.
        # A different SHA might also use a different extraction whitelist.
        state = "legacy_rebuild_required"
    elif expected != fingerprint(actual):
        state = "stale"
    elif check_worktree and sha == git("rev-parse", "HEAD").decode().strip() and dirty_sources():
        state = "dirty_source"
    else:
        state = "fresh"
    if check_graph and hashlib.sha256((index / "graph.json").read_bytes()).hexdigest() != meta["graph_sha256"]:
        state = "corrupt_graph"
    return {"status": state, "target_sha": sha, "source_sha": meta["source_sha"],
            "source_fingerprint": fingerprint(actual), "indexed_files": len(actual)}

def query(index, terms, depth=1, limit=24, edge_limit=36, byte_limit=12000):
    """Rank seeds then walk adjacent edges with deterministic bounded output."""
    if not 0 <= depth <= 2 or not 1 <= limit <= 60 or not 1 <= edge_limit <= 100 or not 1000 <= byte_limit <= 24000:
        raise ValueError("Query bounds exceeded")
    words = [w.casefold() for w in re.findall(r"[\w./:-]+", terms) if w][:12]
    if not words:
        raise ValueError("Provide a symbol, path or topic")
    graph = json.loads((index / "graph.json").read_text(encoding="utf-8"))
    nodes = {str(n["id"]): n for n in graph["nodes"]}
    def rank(n):
        label = str(n.get("label", "")).casefold()
        path = str(n.get("source_file", "")).casefold()
        return sum(12 * (w == label) + 5 * (w in label) + 3 * (w in path) for w in words)
    seeds = sorted((i for i, n in nodes.items() if rank(n)), key=lambda i: (-rank(nodes[i]), i))
    selected = seeds[:max(1, limit // 2)]
    adjacency = {}
    edges = graph.get("links", graph.get("edges", []))
    for e in edges:
        s, t = str(e.get("source")), str(e.get("target"))
        if s in nodes and t in nodes:
            adjacency.setdefault(s, []).append((t, e))
            adjacency.setdefault(t, []).append((s, e))
    seen = set(selected)
    frontier = list(selected)
    for _ in range(depth):
        next_frontier = []
        for i in frontier:
            for other, e in sorted(adjacency.get(i, []), key=lambda p: (-rank(nodes[p[0]]), p[0])):
                if other not in seen and len(selected) < limit:
                    seen.add(other)
                    selected.append(other)
                    next_frontier.append(other)
        frontier = next_frontier
    if depth == 0:
        selected = seeds[:limit]
        seen = set(selected)
    lines = ["# Bounded graph query", "", "Static evidence only; verify source and tests.",
             f"Matched {len(seeds)} seeds; showing at most {limit} nodes.", "", "## Nodes"]
    def clean(value):
        return str(value).replace("\n", " ").replace("\r", " ")[:240]
    def add(line):
        if len(("\n".join(lines) + "\n" + line + "\n").encode("utf-8")) <= byte_limit:
            lines.append(line)
    for i in selected:
        n = nodes[i]
        add(f"- {clean(n.get('label', i))} — {clean(n.get('source_file', '?'))}:{clean(n.get('source_location', '?'))}")
    add("\n## Edges")
    emitted = 0
    for e in edges:
        s, t = str(e.get("source")), str(e.get("target"))
        if s in seen and t in seen and emitted < edge_limit:
            add(f"- {clean(nodes[s].get('label',s))} -> {clean(nodes[t].get('label',t))} ({clean(e.get('relation','?'))}; {clean(e.get('confidence','?'))})")
            emitted += 1
    return "\n".join(lines) + "\n"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, default=Path("graphify-out"))
    parser.add_argument("--revision", default="HEAD")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("verify")
    q = sub.add_parser("query")
    q.add_argument("terms")
    q.add_argument("--depth", type=int, default=1)
    q.add_argument("--limit", type=int, default=24)
    q.add_argument("--max-bytes", type=int, default=12000)
    args = parser.parse_args()
    result = verify(args.index, args.revision, check_graph=args.command == "query")
    print(json.dumps(result, ensure_ascii=False))
    if result["status"] != "fresh":
        return 2
    if args.command == "query":
        print(query(args.index, args.terms, args.depth, args.limit, byte_limit=args.max_bytes), end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
