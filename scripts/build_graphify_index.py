"""Build a reproducible, offline Graphify snapshot and bounded topic indexes.

Only committed source files are copied into an isolated temporary corpus.
Do not use this graph as evidence of runtime behavior or authorization.
"""
import argparse
import ast
import hashlib
import importlib.metadata
import json
import os
import re
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile

UPSTREAM_SHA = "5d962d2da8a9d8f50d632aaa8686d63dcf2450ff"
from graphify_retrieval import manifest, fingerprint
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


# Graphify's extractor does not necessarily emit CSS or JSX event nodes.
# Add bounded, path/line-only source leads for those topics from the same
# isolated, allowlisted revision. Do not copy source text or secrets into MD.
SOURCE_LEAD_PATTERNS = {
    "frontend-components": (r'frontend/src/(?:components|pages)/', r'\b(?:export\s+(?:default\s+)?(?:function|class|const)|function\s+[A-Z]|interface\s+)\b'),
    "frontend-layout": (r'frontend/src/', r'className\s*=|display\s*:\s*(?:flex|grid)|grid-template|flex-wrap|gap\s*:'),
    "design-system": (r'frontend/src/', r'--[\w-]+\s*:|:root\b|@(?:theme|layer)\b|(?:background|color|font-size|border-radius|box-shadow)\s*:'),
    "navigation": (r'frontend/src/', r'\b(?:Routes|Route|Navigate|NavLink|useNavigate|createBrowserRouter|BrowserRouter)\b|(?:path|to)\s*='),
    "responsive-design": (r'frontend/src/', r'@media\b|(?:sm|md|lg|xl|2xl):|min-width|max-width|overflow-x|matchMedia|innerWidth'),
    "interaction-events": (r'frontend/src/', r'\bon(?:Click|Change|Submit|KeyDown|TouchStart|PointerDown|DragStart|DragOver|Drop|Focus|Blur)\s*='),
    "frontend-backend-api": (r'(?:frontend/src/|backend/)', r'\b(?:fetch|axios|apiFetch)\s*\(|\b(?:axios|api)\.\w+\s*\(|@(?:app|router)\.(?:get|post|patch|put|delete)\s*\('),
}
def source_leads(root, selected, topic, max_files=18, per_file=4):
    if topic not in SOURCE_LEAD_PATTERNS or root is None:
        return []
    path_pattern, line_pattern = map(re.compile, SOURCE_LEAD_PATTERNS[topic])
    hits = []
    for path in selected:
        if not path_pattern.search(path) or PurePosixPath(path).suffix.lower() not in {".css",".tsx",".ts",".jsx",".js",".py"}:
            continue
        source = root / path
        if not source.is_file():
            continue
        locations = []
        for number,line in enumerate(source.read_text(encoding="utf-8-sig",errors="replace").splitlines(),1):
            if line_pattern.search(line):
                locations.append(number)
        if locations:
            hits.append((path,locations))
    # CSS and API clients should not disappear behind large page components.
    hits.sort(key=lambda item: (not item[0].endswith(".css"), not bool(re.search(r'(?:api|layout|router|theme|style)',item[0],re.I)),item[0]))
    return [(path,loc[:per_file],len(loc)) for path,loc in hits[:max_files]]


def compact_indexes(graph, output, revision, root=None, selected=()):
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
        leads = source_leads(root, selected, topic)
        if leads:
            lines += ["", "## Supplemental source locations (lexical leads, not graph edges)"]
            for path,loc,total in leads:
                lines.append("- " + path + " — " + ", ".join(f"L{n}" for n in loc) + f" ({total} matches)")
        (queries / (topic + ".md")).write_text("\n".join(lines) + "\n", encoding="utf-8")
        if not chosen:
            with (queries / (topic + ".md")).open("a", encoding="utf-8") as stream:
                stream.write("\nNo static matches; use bounded dynamic query or inspect relevant source directly.\n")


MODULE_GUIDANCE = (
    ("backend/chat_semantic.py", "Structured intent/function/slot schemas, bounded care and temporal fallback.", "Never grant model output authorization; validate literal clues, legal candidates and business state."),
    ("backend/chat_intent.py", "Local query intent, date grammar, operation events and signed read context.", "Do not treat observations as query dates; preserve input validation and context signatures."),
    ("backend/chat_agent.py", "Authenticated agent orchestration, drafts, state transitions and confirmation endpoints.", "Preserve CAS, role validation, draft ownership and atomic writes; do not execute model suggestions."),
    ("backend/chat_drafts.py", "Server-owned report draft preparation and confirmation.", "Revalidate task, assignment, dates, version and permissions at confirmation."),
    ("backend/chat_queries.py", "Execute validated read-only scheduling and workload queries.", "Preserve role scoping and parameterized database access."),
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

def python_import_leads(root, selected, *, source_text=None):
    """Return bounded-source navigation candidates, never graph or runtime edges.

    Only absolute single-module names with exactly one allowlisted Python file
    of that stem are considered. Local/nested imports are included; relative,
    qualified and ambiguous names are deliberately not guessed.
    """
    if root is None and source_text is None:
        return {}
    modules = {}
    for path in selected:
        p = PurePosixPath(path)
        if p.suffix == ".py" and p.stem != "__init__":
            modules.setdefault(p.stem, []).append(path)
    leads = {}
    for path in sorted(selected):
        if not path.endswith(".py"):
            continue
        try:
            if source_text is not None and path not in source_text:
                continue
            text = source_text[path] if source_text is not None else (root / path).read_text(encoding="utf-8-sig")
            tree = ast.parse(text, filename=path)
        except (OSError, UnicodeError, SyntaxError):
            # Missing/unparseable source is not evidence of no dependency.
            continue
        for node in ast.walk(tree):
            names = ([a.name for a in node.names] if isinstance(node, ast.Import)
                     else [node.module] if isinstance(node, ast.ImportFrom) and node.level == 0
                     else [])
            for name in names:
                matches = modules.get(name, ())
                if len(matches) != 1 or matches[0] == path:
                    continue
                target = matches[0]
                leads.setdefault(path, set()).add(("out", target, path, node.lineno))
                leads.setdefault(target, set()).add(("in", path, path, node.lineno))
    return leads


def module_indexes(graph, output, revision, selected, root=None):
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
    import_leads = python_import_leads(root, selected)
    folder = output / "modules"
    folder.mkdir()
    catalog = ["# Module catalog", "", f"Source SHA: `{revision}`", "",
               "Choose the relevant module only. Test candidates are leads, not verified coverage.", ""]
    tests = [p for p in selected if p.startswith(("tests/", "frontend/tests/")) or PurePosixPath(p).name.startswith("test_")]
    for path in selected:
        groups.setdefault(path, [])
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
        if not ns:
            lines.append("- No extracted graph symbol; use relevant topic source locations or inspect required source directly.")
        for n in ns[:35]:
            label = str(n.get("label", n["id"])).replace("\n"," ")[:180]
            lines.append(f"- {label} — `{path}:{loc(n)}`")
        lines += ["", "## Cross-module dependency leads"]
        for direction, other, relation in sorted(neighbors.get(path, ()))[:32]:
            lines.append(f"- {direction}: `{other}` ({relation})")
        if not neighbors.get(path):
            lines.append("- No static cross-module edge found; verify imports and callers.")
        imports = sorted(import_leads.get(path, ()))
        if imports:
            lines += ["", "## Supplemental Python import locations (source leads, not graph edges)",
                      f"Showing {min(len(imports), 32)} of {len(imports)} candidate locations. Verify runtime resolution."]
            for direction, other, source, line in imports[:32]:
                lines.append(f"- {direction}: `{other}` — import at `{source}:L{line}`")
        stem = PurePosixPath(path).stem.casefold().replace("test_", "")
        connected = {q for _,q,_ in neighbors.get(path, ()) if q in tests}
        matching = {p for p in tests if stem in PurePosixPath(p).stem.casefold()}
        lines += ["", "## Test leads (verify actual coverage)"]
        for test in sorted(connected | matching)[:20]:
            lines.append(f"- `{test}`")
        if not connected and not matching:
            lines.append("- No direct static match; consult browser-acceptance or relevant topic index.")
        (folder / key).write_text("\n".join(lines) + "\n", encoding="utf-8")
    (output / "MODULES.md").write_text("\n".join(catalog) + "\n", encoding="utf-8")
    topics = ["# Topic directory", "", f"Source SHA: `{revision}`", "",
              "Read one or two relevant Markdown files, not the full graph.", ""]
    for name in sorted(TOPICS):
        topics.append(f"- [{name}](queries/{name}.md)")
    topics += ["", "[Module catalog](MODULES.md)", ""]
    (output / "INDEX.md").write_text("\n".join(topics), encoding="utf-8")


def page_hashes(index):
    names = ["INDEX.md", "MODULES.md", "GRAPH_REPORT.md"]
    for folder in ("queries", "modules"):
        names.extend(p.relative_to(index).as_posix() for p in (index / folder).glob("*.md"))
    return {name: hashlib.sha256((index / name).read_bytes()).hexdigest() for name in sorted(names)}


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
        compact_indexes(graph, output, revision, root, selected)
        module_indexes(graph, output, revision, selected, root)
        write_json(output / "metadata.json", {
            "source_sha": revision, "source_fingerprint": fingerprint(source_manifest),
            "derived_pages_sha256": fingerprint(page_hashes(output)),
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
