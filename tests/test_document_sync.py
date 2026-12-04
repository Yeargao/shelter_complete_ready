import sys
import hashlib
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import document_sync as sync


def row(sha):
    return ("100644", "blob", sha)


class DocumentSyncTest(unittest.TestCase):
    def setUp(self):
        self.policy = {"groups": [{"id": "a", "document": "a.md", "sources": ["src/*"],
                                   "authorities": ["src/a.py"], "tests": ["test.py"]}],
                       "generated": ["graph/*"], "historical": ["old.md"],
                       "protected": ["ledger.json"], "immutable": ["frozen.json"]}
        self.rows = {"a.md": row("doc"), "src/a.py": row("source"), "test.py": row("test"),
                     "frozen.json": row("frozen"), "ledger.json": row("ledger"),
                     "graph/index.md": row("index"), "old.md": row("old")}

    def report(self, after=None, receipts=None):
        return sync.evaluate("head", "base", self.policy, receipts or {},
                             after if after is not None else self.rows, self.rows, self.rows)

    def test_initial_unknown_not_verified(self):
        self.assertEqual(self.report()["groups"][0]["state"], "UNKNOWN")
        self.assertEqual(self.report()["errors"], [])

    def test_changed_source_requires_review(self):
        report = self.report(dict(self.rows, **{"src/a.py": row("new")}))
        self.assertEqual(report["groups"][0]["state"], "STALE")
        self.assertTrue(report["errors"])

    def test_operational_review_advisory_does_not_certify_research(self):
        report = self.report(dict(self.rows, **{"src/a.py": row("new")}))
        original = list(report["errors"])
        self.assertEqual(sync.operational_errors(report), [])
        self.assertEqual(report["errors"], original)
        self.assertEqual(report["groups"][0]["state"], "STALE")
        report.update(graphify={"status": "fresh"}, graph_impact={}, protected_review=[])
        self.assertIn("final acceptance requires all managed documents reviewed",
                      sync.final_errors(report))

    def test_operational_integrity_failures_are_not_advisory(self):
        after = dict(self.rows, **{"src/a.py": row("new"), "frozen.json": row("changed")})
        report = self.report(after)
        report["errors"].extend(["critical document requires review: unknown",
                                 "registered source reference invalid",
                                 "Graphify index not fresh or verified prior snapshot",
                                 "non-generated deletion requires explicit safety review"])
        self.assertEqual(sync.operational_errors(report), [
            "protected evidence modified/deleted: frozen.json",
            "critical document requires review: unknown",
            "registered source reference invalid",
            "Graphify index not fresh or verified prior snapshot",
            "non-generated deletion requires explicit safety review"])

    def test_review_binds_both_hashes(self):
        after = dict(self.rows, **{"src/a.py": row("new")})
        receipt = {"a": {"source_fingerprint": sync.digest({"src/a.py": "new"}),
                         "document_blob": "doc", "reason": "checked content against change"}}
        self.assertEqual(self.report(after, receipt)["groups"][0]["state"], "CURRENT")
        after["a.md"] = row("different")
        self.assertEqual(self.report(after, receipt)["groups"][0]["state"], "STALE")

    def test_protection_and_orthogonal_generation(self):
        after = dict(self.rows)
        del after["ledger.json"]
        after["frozen.json"] = row("changed")
        report = self.report(after)
        self.assertEqual(len(report["errors"]), 2)
        generated = next(x for x in report["files"] if x["path"] == "graph/index.md")
        self.assertEqual(generated["generation"], "GENERATED")
        self.assertFalse(generated["auto_delete"])

    def test_relative_link_and_fenced_example(self):
        self.assertEqual(sync.local_links("a.md", "[ok](src/a.py)\n[bad](missing.py)\n~~~\n[x](no.py)\n~~~", self.rows),
                         [{"path": "a.md", "line": 2, "target": "missing.py"}])

    def test_repeatable_and_duplicate_candidate(self):
        after = dict(self.rows, **{"duplicate.md": row("doc")})
        first = self.report(after)
        self.assertEqual(first, self.report(after))
        self.assertEqual(first["duplicate_candidates"], [["a.md", "duplicate.md"]])

    def test_reference_symbol_and_line(self):
        content = "def target():\n    pass\n"
        self.assertIsNone(sync.check_reference({"symbol": "target", "line": 1}, content))
        self.assertEqual(sync.check_reference({"symbol": "target", "line": 2}, content), "line moved: target")
        self.assertEqual(sync.check_reference({"symbol": "absent"}, content), "symbol not found: absent")

    def test_bounded_graph_impact(self):
        with tempfile.TemporaryDirectory() as directory:
            index = Path(directory)
            (index / "modules").mkdir()
            seed = "backend/chat_semantic.py"
            key = hashlib.sha256(seed.encode()).hexdigest()[:16] + ".md"
            (index / "modules" / key).write_text("- in: \x60backend/chat_agent.py\x60 (calls)\n", encoding="utf-8")
            group = {"id": "semantic", "document": "a.md", "dependencies": ["backend/chat_agent.py"]}
            report = sync.graph_impacts(index, [seed], [group])
            self.assertEqual(report["possible_impacts"][0]["via"], ["backend/chat_agent.py"])
            self.assertIn("backend/chat_agent.py", report["missing_module_pages"])
            bounded = sync.graph_impacts(index, [seed], [group], max_nodes=1)
            self.assertTrue(bounded["truncated"])
            self.assertEqual(bounded["possible_impacts"], [])

    def test_active_state_ignores_historical_branch(self):
        text = ("- Active branch: improve/current\n- Active PR: 6\n- Active phase: N2\n"
                "- N2 gate: IN_PROGRESS\n- N3 state: NOT_STARTED\n- NF state: NOT_STARTED\n"
                "\n---\n- Active branch: obsolete\n- Active PR: 4\n")
        _, errors = sync.active_state(text, "improve/current", "6")
        self.assertEqual(errors, [])
        _, errors = sync.active_state(text, "other", "6")
        self.assertIn("active branch mismatch", errors)
        _, errors = sync.active_state(text.replace("N3 state: NOT_STARTED", "N3 state: IN_PROGRESS"))
        self.assertIn("N3/NF cannot start before N2 verification", errors)

    def test_user_authorized_early_n3_is_development_only(self):
        active = ("- Active branch: improve/current\n- Active PR: 6\n- Active phase: N3\n"
                  "- N2 gate: IN_PROGRESS\n- N3 state: IN_PROGRESS\n- NF state: NOT_STARTED\n"
                  "- N3 early-start authorization: USER_2026-11-29\n")
        state, errors = sync.active_state(active)
        self.assertEqual(errors, [])
        _, errors = sync.active_state(active.replace("NF state: NOT_STARTED", "NF state: IN_PROGRESS"))
        self.assertTrue(errors)
        _, errors = sync.active_state(active.replace("USER_2026-11-29", "UNKNOWN"))
        self.assertTrue(errors)
        report = {"active_state": state, "graphify": {"status": "fresh"}, "pending": [],
                  "unmapped_changed_source": [], "graph_impact": {}, "protected_review": []}
        self.assertIn("final acceptance requires N2 verification; early N3 start is not acceptance", sync.final_errors(report))
        self.assertIn("final acceptance requires N3 verification", sync.final_errors(report))

    def test_final_gate_rejects_unreviewed_documents_and_prior_graph(self):
        report = {"graphify": {"status": "prior_graph_only"}, "pending": [{"id": "a"}],
                  "unmapped_changed_source": [], "graph_impact": {}, "protected_review": []}
        self.assertEqual(len(sync.final_errors(report)), 2)
        report["graphify"]["status"] = "fresh"
        report["pending"] = []
        self.assertEqual(sync.final_errors(report), [])

    def test_literal_endpoint(self):
        content = "@app.get('/api/animals')\ndef animals():\n    pass\n"
        self.assertIsNone(sync.check_reference({"endpoint": "/api/animals", "method": "GET"}, content))
        self.assertIn("not found", sync.check_reference({"endpoint": "/api/animals", "method": "POST"}, content))

    def test_coverage_and_protected_review_required(self):
        report = {"graphify": {"status": "fresh"}, "pending": [],
                  "unmapped_changed_source": ["a"], "graph_impact": {"truncated": True},
                  "protected_review": [{"reviewed": False}]}
        self.assertEqual(len(sync.final_errors(report)), 2)
        report["coverage_reviewed"] = True
        report["protected_review"][0]["reviewed"] = True
        self.assertEqual(sync.final_errors(report), [])

    def test_pending_acknowledgement_is_not_acceptance(self):
        after = dict(self.rows, **{"src/a.py": row("new")})
        receipt = {"a": {"source_fingerprint": sync.digest({"src/a.py": "new"}),
                         "document_blob": "doc", "status": "pending",
                         "reason": "review outstanding"}}
        report = self.report(after, receipt)
        self.assertEqual(report["groups"][0]["state"], "STALE")
        self.assertTrue(report["pending"][0]["acknowledged_pending"])
        self.assertEqual(report["errors"], [])
        after["src/a.py"] = row("different")
        self.assertTrue(self.report(after, receipt)["errors"])

    def test_protect_bootstrap_even_when_pr_base_lacks_path(self):
        after = dict(self.rows)
        del after["frozen.json"]
        comparison = dict(after)
        report = sync.evaluate("head", "base", self.policy, {}, after, self.rows, comparison)
        self.assertIn("protected evidence modified/deleted: frozen.json", report["errors"])

    def test_append_only_intermediate_evidence_cannot_be_rewritten(self):
        self.assertEqual(sync.append_only_errors([("a", b"old"), ("b", b"old new"), ("c", b"old new more")]), [])
        self.assertTrue(sync.append_only_errors([("a", b"old"), ("b", b"old evidence"), ("c", b"old fake")]))
        self.assertTrue(sync.append_only_errors([("a", b"old"), ("b", None)]))

    def test_duplicate_active_field_rejected(self):
        text = "- Active branch: old\n- Active branch: current\n"
        _, errors = sync.active_state(text, "current")
        self.assertIn("duplicate active checkpoint field: Active branch", errors)


if __name__ == "__main__":
    unittest.main()
