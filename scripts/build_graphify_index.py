"""Build a reproducible, offline Graphify snapshot and bounded topic indexes.

Only committed source files are copied into an isolated temporary corpus.
Do not use this graph as evidence of runtime behavior or authorization.
"""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile

UPSTREAM_SHA = "5d962d2da8a9d8f50d632aaa8686d63dcf2450ff"
SOURCE_ROOTS = ("backend/", "frontend/src/", "frontend/tests/", "tests/", "scripts/", "stage2_training/", ".github/workflows/")
EXTENSIONS = {".py", ".ts", ".tsx", ".js", ".jsx", ".sql", ".css", ".ps1", ".sh", ".yml", ".yaml"}
TOPICS = {
    "intent-router": ("chat_intent", "chat_agent", "shelter_chat", "operationevent"),
    "dialogue-state": ("dialogue_state", "chat_drafts", "chat_page_context", "session", "slot"),
    "gemini-budget": ("gemini", "chat_telemetry", "llm_service", "care_dialogue"),
    "transaction-safety": ("report_reversal", "weekly_schema", "chat_drafts", "cas", "migration"),
    "workflow-graph": ("task_instance_graph", "chat_workflow_queries", "care_workflow", "weekly_schedule"),
    "research-experiments": ("run_hybrid_scenarios", "analyze_chatbot_experiment", "benchmark_reversal_preview", "run_real_chatbot_experiment", "hybrid_corpus"),
    "browser-acceptance": ("test_chatbot_browser_acceptance", "shelterchat", "test_chatbot_visual_regression"),
}

def git(*args):
    return subprocess.check_output(["git", *args])

def eligible(name):
    p = PurePosixPath(name)
    if not name.startswith(SOURCE_ROOTS) or p.suffix.lower() not in EXTENSIONS:
        return False
    return not any(part.lower().startswith((".", "secret", "credential")) and part != ".github" or part.lower() in {"node_modules", "dist", "build", "outputs", "inputs", "__pycache__", "vendor", "graphify-out"} for part in p.parts)

def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def compact_indexes(graph, output, revision):
    nodes = graph["nodes"]
    edges = graph.get("links", graph.get("edges", []))
    by_id = {str(n["id"]): n for n in nodes}
    queries = output / "queries"
    queries.mkdir(exist_ok=True)
    for topic, words in TOPICS.items():
        def rank(n):
            source = str(n.get("source_file", "")).lower()
            label = str(n.get("label", "")).lower()
            return sum(3 * (w in source) + 5 * (w in label) for w in words)
        hits = sorted((n for n in nodes if rank(n)), key=lambda n: (-rank(n), str(n["id"])))
        chosen = hits[:35]
        ids = {str(n["id"]) for n in chosen}
        linked = []
        for e in edges:
            s, t = str(e.get("source")), str(e.get("target"))
            if (s in ids or t in ids) and s in by_id and t in by_id:
                linked.append(e)
        linked.sort(key=lambda e: (not (str(e.get("source")) in ids and str(e.get("target")) in ids), str(e.get("source")), str(e.get("target")), str(e.get("relation", ""))))
        lines = [f"# {topic}", "", f"Source SHA: `{revision}`", "", f"Matched {len(hits)} nodes; showing {len(chosen)} nodes and up to 40 adjacent edges.", "Static extraction only; verify all edges against source.", "", "## Nodes"]
        for n in chosen:
            lines.append(f"- {n.get('label', n['id'])} — `{n.get('source_file', '?')}:{n.get('source_location', '?')}`")
        lines += ["", "## Edges"]
        for e in linked[:40]:
            s, t = by_id[str(e["source"])], by_id[str(e["target"])]
            lines.append(f"- {s.get('label', s['id'])} → {t.get('label', t['id'])} ({e.get('relation', e.get('type', '?'))}; {e.get('confidence', 'unknown')})")
        (queries / (topic + ".md")).write_text("\n".join(lines) + "\n", encoding="utf-8")
        if not chosen:
            raise RuntimeError(f"No graph nodes for {topic}")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="graphify-out")
    args = parser.parse_args()
    revision = git("rev-parse", "HEAD").decode().strip()
    output = Path(args.output).resolve()
    if output.exists():
        raise SystemExit(f"Output exists: {output}; use a fresh output directory")
    names = git("ls-tree", "-r", "--name-only", "-z", revision).decode().split("\0")
    selected = [n for n in names if n and eligible(n)]
    with tempfile.TemporaryDirectory(prefix="shelter-graph-") as tmp:
        root = Path(tmp)
        for name in selected:
            p = root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(git("show", f"{revision}:{name}"))
        env = dict(os.environ)
        for name in list(env):
            if name.endswith("_API_KEY") or name in {"OPENAI_BASE_URL", "OLLAMA_BASE_URL", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN", "GH_TOKEN", "GITHUB_TOKEN", "GRAPHIFY_OUT"}:
                env.pop(name, None)
        env.update(GRAPHIFY_BACKEND="none", GRAPHIFY_QUERY_LOG_DISABLE="1")
        subprocess.run([sys.executable, "-m", "graphify", "extract", ".", "--code-only"], cwd=root, env=env, check=True)
        generated = root / "graphify-out"
        if not (generated / "GRAPH_REPORT.md").is_file():
            subprocess.run([sys.executable, "-m", "graphify", "cluster-only", ".", "--no-label", "--backend=none"], cwd=root, env=env, check=True)
        output.mkdir(parents=True)
        for name in ("graph.json", "GRAPH_REPORT.md", "graph.html"):
            p = generated / name
            if p.is_file():
                shutil.copyfile(p, output / name)
        graph_file = output / "graph.json"
        graph = json.loads(graph_file.read_text(encoding="utf-8"))
        if not graph.get("nodes") or not graph.get("links", graph.get("edges")):
            raise RuntimeError("Empty graph")
        compact_indexes(graph, output, revision)
        write_json(output / "metadata.json", {
            "source_sha": revision, "graphify_upstream_sha": UPSTREAM_SHA,
            "graphify_version": importlib.metadata.version("graphifyy"),
            "scope": "committed allowlisted source only; offline tree-sitter; no LLM",
            "source_files": len(selected), "nodes": len(graph["nodes"]),
            "edges": len(graph.get("links", graph.get("edges", []))),
            "graph_sha256": hashlib.sha256(graph_file.read_bytes()).hexdigest(),
            "html_available": (output / "graph.html").is_file(),
        })
    print((output / "metadata.json").read_text(encoding="utf-8"))

if __name__ == "__main__":
    main()
