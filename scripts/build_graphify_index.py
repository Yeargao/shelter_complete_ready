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
from graphify_retrieval import eligible, manifest, fingerprint
TOPICS = {
    "intent-router": ("chat_intent", "chat_agent", "shelter_chat", "operationevent"),
    "dialogue-state": ("dialogue_state", "chat_drafts", "chat_page_context", "session", "slot"),
    "gemini-budget": ("gemini", "chat_telemetry", "llm_service", "care_dialogue"),
    "transaction-safety": ("report_reversal", "weekly_schema", "chat_drafts", "cas", "migration"),
    "workflow-graph": ("task_instance_graph", "chat_workflow_queries", "care_workflow", "weekly_schedule"),
    "research-experiments": ("run_hybrid_scenarios", "analyze_chatbot_experiment", "benchmark_reversal_preview", "run_real_chatbot_experiment", "hybrid_corpus"),
    "browser-acceptance": ("test_chatbot_browser_acceptance", "shelterchat", "test_chatbot_visual_regression"),
    "frontend-components": ("frontend/src/components/", "frontend/src/pages/"),
    "frontend-layout": ("layout", "frontend/src/pages/", "calendar", "workbench"),
    "design-system": (".css", "theme", "button", "badge", "card", "style"),
    "navigation": ("router", "frontend/src/app", "nav", "route", "login"),
    "responsive-design": ("responsive", "mobile", "calendar", "viewport", ".css"),
    "interaction-events": ("onclick", "onchange", "ondrag", "handle", "submit", "confirm"),
    "frontend-backend-api": ("frontend/src/api", "axios", "fetch", "router", "endpoint", "backend/main.py"),
    "semantic-parser": ("chat_semantic", "chat_intent", "care_dialogue", "semanticselection"),
    "function-registry": ("functionspec", "functions", "chat_semantic", "chat_queries", "smart_tools", "chat_workflows"),
}

def git(*args):
    return subprocess.check_output(["git", *args])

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
            with (queries / (topic + ".md")).open("a", encoding="utf-8") as stream:
                stream.write("\nNo static matches; use bounded dynamic query or inspect relevant source directly.\n")


MODULE_GUIDANCE = (
    ("backend/chat_", "Chatbot routing, parsing, state or draft services.", "Preserve authentication, role scope, CAS, confirmation, budgets and factual responses."),
    ("backend/care_", "Care rules, outcomes or language mapping.", "Preserve valid outcomes and transition rules; avoid duplicate business writers."),
    ("backend/shelter_chat", "Authenticated read-only query entry.", "Do not introduce write side effects or send private records to the model."),
    ("backend/llm_", "Model transport, usage and limits.", "Do not reset ledgers, expose credentials or bypass limits."),
    ("backend/report_", "Reversal and reporting services.", "Verify transaction atomicity, provenance and downstream tasks."),
    ("backend/weekly_", "Weekly task and scheduling services.", "Preserve assignment, dates, capacity, role and migration constraints."),
    ("backend/", "Backend source; inspect actual entry points before editing.", "Verify permissions, database effects, compatibility and existing tests."),
    ("frontend/src/pages/", "Page-level UI and user journeys.", "Preserve business meanings, keyboard/touch interactions and API contracts; capture before/after views."),
    ("frontend/src/components/", "Reusable UI components.", "Check all consumers, responsive behavior, accessibility and semantic colors."),
    ("frontend/src/", "Frontend infrastructure, styles or API integration.", "Check relevant consumers, responsive layout, types and existing UI tests."),
    ("tests/", "Regression or research test code.", "Do not alter frozen fixtures or acceptance thresholds to pass a failure."),
    ("frontend/tests/", "Frontend regression tests.", "Do not mask unintended visual or interaction changes."),
    ("scripts/", "Development and research tooling.", "Use bounded output, verify source versions and avoid secrets."),
    (".github/workflows/", "CI workflow.", "Keep branch safety, pinned provenance and permissions; never force push."),
)

def module_indexes(graph, output, revision, selected):
    """Per-module navigation, with bounded symbols and adjacent dependencies."""
    nodes = graph["nodes"]
    by_id = {str(n["id"]): n for n in nodes}
    groups = {}
    for n in nodes:
        path = str(n.get("source_file", "")).removeprefix("./")
        if path in selected:
            groups.setdefault(path, []).append(n)
    links = graph.get("links", graph.get("edges", []))
    neighbors = {}
    for e in links:
        a, b = by_id.get(str(e.get("source"))), by_id.get(str(e.get("target")))
        if not a or not b:
            continue
        p, q = (str(n.get("source_file", "")).removeprefix("./") for n in (a,b))
        if p != q and p in groups and q in groups:
            relation = str(e.get("relation", e.get("type", "?")))
            neighbors.setdefault(p, set()).add(("out", q, relation))
            neighbors.setdefault(q, set()).add(("in", p, relation))
    folder = output / "modules"
    folder.mkdir()
    catalog = ["# Module catalog", "", f"Source SHA: `{revision}`", "",
               "Choose the relevant module only. Test candidates are leads, not verified coverage.", ""]
    tests = [p for p in selected if p.startswith(("tests/", "frontend/tests/")) or PurePosixPath(p).name.startswith("test_")]
    for path, ns in sorted(groups.items()):
        key = hashlib.sha256(path.encode()).hexdigest()[:16] + ".md"
        purpose, caution = next(((p,c) for prefix,p,c in MODULE_GUIDANCE if path.startswith(prefix)),
                                ("Configuration or source module.", "Verify configuration and consumers."))
        catalog.append(f"- [{path}](modules/{key}) — {purpose}")
        lines = [f"# {path}", "", f"Source SHA: `{revision}`", "", "## Purpose", purpose,
                 "", "## Modification constraints", caution, "", "## Entry points and symbols"]
        def loc(n):
            return str(n.get("source_location", "?"))
        ns = sorted(ns, key=lambda n: (loc(n), str(n["id"])))
        for n in ns[:35]:
            label = str(n.get("label", n["id"])).replace("\n"," ")[:180]
            lines.append(f"- {label} — `{path}:{loc(n)}`")
        lines += ["", "## Cross-module dependency leads"]
        for direction, other, relation in sorted(neighbors.get(path, ()))[:32]:
            lines.append(f"- {direction}: `{other}` ({relation})")
        if not neighbors.get(path):
            lines.append("- No static cross-module edge found; verify imports and callers.")
        stem = PurePosixPath(path).stem.casefold().replace("test_", "")
        connected = {q for _,q,_ in neighbors.get(path, ()) if q in tests}
        matching = {p for p in tests if stem in PurePosixPath(p).stem.casefold()}
        lines += ["", "## Test leads (verify actual coverage)"]
        for test in sorted(connected | matching)[:20]:
            lines.append(f"- `{test}`")
        if not connected and not matching:
            lines.append("- No direct static match; consult browser-acceptance or relevant topic index.")
        (folder / key).write_text("\n".join(lines) + "\n", encoding="utf-8")
    # Include configuration paths without an extracted symbol.
    for path in sorted(set(selected) - set(groups)):
        catalog.append(f"- `{path}` — no extracted symbols; inspect directly only when relevant.")
    (output / "MODULES.md").write_text("\n".join(catalog) + "\n", encoding="utf-8")
    topics = ["# Topic directory", "", f"Source SHA: `{revision}`", "",
              "Read one or two relevant Markdown files, not the full graph.", ""]
    for name in sorted(TOPICS):
        topics.append(f"- [{name}](queries/{name}.md)")
    topics += ["", "[Module catalog](MODULES.md)", ""]
    (output / "INDEX.md").write_text("\n".join(topics), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="graphify-out")
    args = parser.parse_args()
    revision = git("rev-parse", "HEAD").decode().strip()
    output = Path(args.output).resolve()
    if output.exists():
        raise SystemExit(f"Output exists: {output}; use a fresh output directory")
    source_manifest = manifest(revision)
    selected = sorted(source_manifest)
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
        module_indexes(graph, output, revision, selected)
        write_json(output / "metadata.json", {
            "source_sha": revision, "source_fingerprint": fingerprint(source_manifest),
            "manifest_version": 1, "graphify_upstream_sha": UPSTREAM_SHA,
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
