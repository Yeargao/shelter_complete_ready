import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import graphify_retrieval as gr
import build_graphify_index as builder

class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.index = self.root / "graphify-out"
        self.index.mkdir()
        self.cwd = Path.cwd()
        os.chdir(self.root)
        self.addCleanup(os.chdir, self.cwd)
        self.run_git("init", "-q")
        self.run_git("config", "user.email", "test@example.invalid")
        self.run_git("config", "user.name", "Graphify test")
        (self.root / "backend").mkdir()
        (self.root / "backend/a.py").write_text("def entry():\n    return 1\n", encoding="utf-8")
        (self.root / "backend/test_a.py").write_text("def test_entry():\n    pass\n", encoding="utf-8")
        self.run_git("add", "backend")
        self.run_git("commit", "-qm", "initial")
        self.sha = self.run_git("rev-parse", "HEAD").strip()
        self.graph = {"nodes":[
            {"id":"a", "label":"entry", "source_file":"backend/a.py", "source_location":"L1"},
            {"id":"b", "label":"test_entry", "source_file":"backend/test_a.py", "source_location":"L1"}],
            "links":[{"source":"b","target":"a","relation":"calls","confidence":"EXTRACTED"}]}
        blob = json.dumps(self.graph).encode()
        (self.index/"graph.json").write_bytes(blob)
        (self.index/"metadata.json").write_text(json.dumps({
            "source_sha":self.sha, "source_fingerprint":gr.fingerprint(gr.manifest(self.sha)),
            "graph_sha256":hashlib.sha256(blob).hexdigest()}), encoding="utf-8")
    def run_git(self, *args):
        return subprocess.check_output(["git", *args], text=True)
    def test_fresh_after_document_only_commit(self):
        (self.root/"PROGRESS.md").write_text("progress", encoding="utf-8")
        self.run_git("add", "PROGRESS.md")
        self.run_git("commit", "-qm", "docs")
        self.assertEqual(gr.verify(self.index)["status"], "fresh")
    def test_publication_guard_retains_fresh_index_across_evidence_commit(self):
        meta=json.loads((self.index/"metadata.json").read_text(encoding="utf-8"))
        meta["manifest_version"]=1
        (self.index/"metadata.json").write_text(json.dumps(meta),encoding="utf-8")
        for filename in ("INDEX.md","MODULES.md","GRAPH_REPORT.md"):
            (self.index/filename).write_text("generated",encoding="utf-8")
        for directory in ("queries","modules"):
            (self.index/directory).mkdir()
            (self.index/directory/"entry.md").write_text("generated",encoding="utf-8")
        self.assertTrue(gr.committed_index_current(self.index))
        (self.root/"stages").mkdir()
        (self.root/"stages/PREMERGE_ACCEPTANCE.json").write_text("{}",encoding="utf-8")
        self.run_git("add","stages/PREMERGE_ACCEPTANCE.json")
        self.run_git("commit","-qm","verification evidence")
        self.assertTrue(gr.committed_index_current(self.index))
        (self.index/"graph.json").write_text("{}",encoding="utf-8")
        self.assertFalse(gr.committed_index_current(self.index))
        (self.index/"graph.json").write_bytes(json.dumps(self.graph).encode())
        (self.root/"backend/a.py").write_text("def entry(): return 2",encoding="utf-8")
        self.run_git("add","backend/a.py")
        self.run_git("commit","-qm","source change")
        self.assertFalse(gr.committed_index_current(self.index))

    def test_dirty_and_stale(self):
        (self.root/"backend/a.py").write_text("def entry():\n    return 2\n", encoding="utf-8")
        self.assertEqual(gr.verify(self.index)["status"], "dirty_source")
        self.run_git("add", "backend/a.py")
        self.run_git("commit", "-qm", "change")
        self.assertEqual(gr.verify(self.index)["status"], "stale")
    def test_untracked_and_staged_source(self):
        (self.root/"backend/new.py").write_text("x=1", encoding="utf-8")
        self.assertEqual(gr.verify(self.index)["status"], "dirty_source")
        self.run_git("add", "backend/new.py")
        self.assertEqual(gr.verify(self.index)["status"], "dirty_source")
    def test_legacy_and_corruption(self):
        self.assertEqual(gr.verify(self.index, check_graph=True)["status"], "fresh")
        (self.index/"graph.json").write_text("{}", encoding="utf-8")
        self.assertEqual(gr.verify(self.index, check_graph=True)["status"], "corrupt_graph")
        (self.index/"metadata.json").write_text(json.dumps({"source_sha":self.sha}), encoding="utf-8")
        self.assertEqual(gr.verify(self.index)["status"], "legacy_rebuild_required")
    def test_method_and_module_query_preserves_cross_module_call(self):
        graph = {"nodes": [
            {"id": "module", "label": "service.py", "source_file": "service.py"},
            {"id": "method", "label": ".refresh()", "source_file": "service.py"},
            {"id": "peer", "label": "helper()", "source_file": "service.py"},
            {"id": "external", "label": "write()", "source_file": "storage.py"}],
            "links": [{"source": "method", "target": target, "relation": "calls"}
                      for target in ("peer", "external")]}
        (self.index / "graph.json").write_text(json.dumps(graph), encoding="utf-8")
        result = gr.query(self.index, "service.py refresh", limit=2)
        self.assertIn(".refresh() — service.py", result)
        self.assertIn("write() — storage.py", result)

    def test_module_navigation_local_import_locations_are_not_graph_edges(self):
        selected = ["backend/entry.py", "backend/store.py", "backend/rules.py",
                    "backend/duplicate.py", "tests/duplicate.py", "tests/broken.py"]
        sources = {"backend/entry.py": "def run():\n    import store as data\n    from rules import check\n    import duplicate\n    import missing\n    from . import rules\n",
                   "backend/store.py": "", "backend/rules.py": "",
                   "backend/duplicate.py": "", "tests/duplicate.py": "",
                   "tests/broken.py": "def invalid("}
        for path, source in sources.items():
            p = self.root/path
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(source, encoding="utf-8")
        original = json.dumps(self.graph, sort_keys=True)
        builder.module_indexes(self.graph, self.index, self.sha, selected, self.root)
        def module(path):
            key = hashlib.sha256(path.encode()).hexdigest()[:16]+".md"
            return (self.index/"modules"/key).read_text(encoding="utf-8")
        entry = module("backend/entry.py")
        self.assertIn("Supplemental Python import locations (source leads, not graph edges)", entry)
        self.assertIn("out: `backend/store.py` — import at `backend/entry.py:L2`", entry)
        self.assertIn("out: `backend/rules.py` — import at `backend/entry.py:L3`", entry)
        self.assertNotIn("duplicate.py", entry)
        self.assertNotIn("missing", entry)
        self.assertNotIn("entry.py:L6", entry)
        self.assertIn("in: `backend/entry.py` — import at `backend/entry.py:L2`", module("backend/store.py"))
        self.assertEqual(json.dumps(self.graph, sort_keys=True), original)

    def test_supplemental_import_output_is_bounded_and_deterministic(self):
        selected = ["backend/entry.py", "backend/store.py"]
        (self.root/"backend/entry.py").write_text(
            "def run():\n" + "    import store\n"*40 +
            "    import package.store\n    from .store import item\n", encoding="utf-8")
        (self.root/"backend/store.py").write_text("", encoding="utf-8")
        original = json.dumps(self.graph, sort_keys=True)
        results = []
        for index, paths in enumerate((selected, list(reversed(selected)))):
            output = self.root/f"repeat-{index}"
            output.mkdir()
            builder.module_indexes(self.graph, output, self.sha, paths, self.root)
            results.append({p.relative_to(output).as_posix():p.read_bytes()
                            for p in output.rglob("*.md")})
        self.assertEqual(results[0], results[1])
        for path, direction in (("backend/entry.py", "out"), ("backend/store.py", "in")):
            key = hashlib.sha256(path.encode()).hexdigest()[:16]+".md"
            page = results[0]["modules/"+key].decode("utf-8")
            self.assertIn("Showing 32 of 40 candidate locations.", page)
            lines = [line for line in page.splitlines() if "— import at" in line]
            self.assertEqual(len(lines), 32)
            self.assertTrue(all(line.startswith("- "+direction+":") for line in lines))
            self.assertIn("backend/entry.py:L2", lines[0])
            self.assertIn("backend/entry.py:L33", lines[-1])
        self.assertEqual(json.dumps(self.graph, sort_keys=True), original)

    def test_query_bounded_and_module_navigation(self):
        result = gr.query(self.index, "entry", limit=2, byte_limit=1000)
        self.assertIn("backend/a.py:L1", result)
        self.assertIn("test_entry", result)
        self.assertLessEqual(len(result.encode()), 1000)
        with self.assertRaises(ValueError):
            gr.query(self.index, "entry", depth=3)
        builder.compact_indexes(self.graph, self.index, self.sha)
        builder.module_indexes(self.graph, self.index, self.sha, list(gr.manifest(self.sha)))
        self.assertTrue((self.index/"queries/semantic-parser.md").is_file())
        self.assertTrue((self.index/"queries/design-system.md").is_file())
        self.assertIn("backend/a.py", (self.index/"MODULES.md").read_text(encoding="utf-8"))
        self.assertEqual(len(list((self.index/"modules").glob("*.md"))), 2)
    def test_read_and_usage(self):
        output, count = gr.read_source("backend/a.py",1,2,self.sha)
        self.assertEqual(count,2)
        self.assertIn("2:     return 1", output)
        with self.assertRaises(ValueError):
            gr.read_source("backend/a.py",1,301,self.sha)
        log = self.root/"usage.jsonl"
        result = gr.record_usage("test-1",["backend/a.py:1-2","backend/a.py:2-2"],
            ["graphify-out/metadata.json"],3,None,10,log)
        self.assertEqual(result["source_files"],1)
        self.assertEqual(result["source_lines_delivered"],3)
        self.assertIsNone(json.loads(log.read_text())["tokens"])
    def test_whitelist(self):
        self.assertTrue(gr.eligible("frontend/package-lock.json"))
        self.assertFalse(gr.eligible("backend/.env"))
        self.assertFalse(gr.eligible("backend/credentials.py"))
        self.assertFalse(gr.eligible("backend/private.sqlite"))
        self.assertFalse(gr.eligible("graphify-out/graph.json"))

if __name__ == "__main__":
    unittest.main()
