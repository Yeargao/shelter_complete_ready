import sys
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


if __name__ == "__main__":
    unittest.main()
