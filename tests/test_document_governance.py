"""Shadow migration fixtures. Reviewer identities and platform decisions here are synthetic."""

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import document_governance as dg
import document_review as review
import document_sync as sync

CSS = ".brand-icon{width:41px;height:41px;border-radius:12px;background:#14b8a6;display:grid;place-items:center;color:white;font-size:25px}"
STYLE = "frontend/src/index.css"


def tree(files):
    return {p: ("100644", "blob", sync.digest(s)) for p, s in files.items()}


class GovernanceTest(unittest.TestCase):
    def setUp(self):
        self.before = {
            STYLE: "p{}" + CSS,
            "safe.py": "def eligible():\n    return True\n",
            "ui.ts": "show()",
            "care.md": "care rules",
            "ui.md": "GUI",
            "old.md": "frozen",
            "PROGRESS.md": "start",
            "CODEOWNERS": "owners",
        }
        self.groups = [
            {"id": g, "document": doc, "sources": [STYLE, src], "authorities": [src]}
            for g, doc, src in [
                ("care", "care.md", "safe.py"),
                ("ui", "ui.md", "ui.ts"),
            ]
        ]
        self.spec = {
            "version": dg.VERSION,
            "document_classes": {"ui": "architecture", "care": "safety"},
            "contracts": [
                {
                    "id": "RULE",
                    "groups": ["care"],
                    "authority_group": "care",
                    "source": "safe.py",
                    "symbol": "eligible",
                    "requires": [],
                },
                {
                    "id": "UI",
                    "groups": ["ui"],
                    "authority_group": "ui",
                    "source": "ui.ts",
                    "requires": ["RULE"],
                },
            ],
            "decorative_leaf": {
                "path": STYLE,
                "frontend_digest": sync.digest({}),
                "stylesheet_digest": dg.decorative_radius(self.before[STYLE]),
                "review_groups": ["ui"],
            },
        }
        self.policy = {
            "groups": self.groups,
            "historical": ["old.md"],
            "immutable": ["old.md"],
            "protected": [],
            "generated": [],
            "governance_shadow": self.spec,
        }
        self.after = self.before.copy()
        old = tree(self.before)
        self.receipts = {
            g["id"]: {
                "reason": "fixture only",
                "document_blob": old[g["document"]][2],
                "source_fingerprint": sync.digest(sync.source_rows(old, g["sources"])),
            }
            for g in self.groups
        }

    def audit(self, fresh=True):
        old, new = tree(self.before), tree(self.after)
        r = sync.evaluate("head", "base", self.policy, self.receipts, new, old, old)
        return dg.report_for(
            r,
            self.policy,
            new,
            old,
            lambda rev, p: (self.after if rev == "head" else self.before)[p],
            graph_verified=fresh,
        )

    def test_t01_decorative_proof_retains_scope_only_in_shadow(self):
        original = self.audit()["groups"][0]["scope_digest"]
        self.after[STYLE] = self.before[STYLE].replace("12px", "13px")
        r = self.audit()
        self.assertTrue(r["decorative_proof"])
        self.assertEqual([g["impact"] for g in r["groups"]], ["UNAFFECTED", "IMPACTED"])
        self.assertEqual(r["groups"][0]["scope_digest"], original)
        self.assertEqual([g["legacy_state"] for g in r["groups"]], ["STALE", "STALE"])
        self.assertTrue(r["legacy_errors"])
        self.assertFalse(r["release_authorized"])

    def test_t02_safety_style_or_new_consumer_invalidates_proof(self):
        for css in [
            CSS + "button{display:none}",
            CSS.replace("display:grid", "display:none"),
        ]:
            self.after[STYLE] = "p{}" + css
            self.assertFalse(self.audit()["decorative_proof"])
            self.assertEqual(self.audit()["groups"][0]["impact"], "IMPACTED")
        self.after[STYLE] = self.before[STYLE].replace("12px", "13px")
        self.after["frontend/consumer.js"] = "useStyle()"
        self.assertFalse(self.audit()["decorative_proof"])

    def test_t03_t04_rule_changes_cross_business_and_ui_contracts(self):
        self.after["safe.py"] = self.before["safe.py"].replace("True", "False")
        r = self.audit()
        self.assertEqual([g["impact"] for g in r["groups"]], ["IMPACTED", "IMPACTED"])
        self.assertEqual(r["groups"][1]["affected_contracts"]["UI"], ["RULE", "UI"])
        self.assertEqual(r["source_symbols"]["safe.py"], ["eligible"])
        actual = json.loads((ROOT / sync.POLICY).read_text())["governance_shadow"][
            "contracts"
        ]
        catalog = {c["id"]: c for c in actual}
        for seed in ["ACCESS.ROLE", "SCHEDULE.SCHEMA", "CARE.ELIGIBILITY"]:
            self.assertIn("P17.D.REMINDER", dg.dependency_paths(catalog, [seed]))

    def test_t05_progress_is_independent_and_retains_valid_scope(self):
        initial = self.audit()["groups"]
        self.after["PROGRESS.md"] += "\nverified event"
        self.assertEqual(initial, self.audit()["groups"])

    def test_t06_t07_dynamic_new_deleted_renamed_and_cyclic(self):
        self.after["dynamic.py"] = "plugin()"
        self.assertEqual(
            [g["impact"] for g in self.audit()["groups"]], ["UNKNOWN", "UNKNOWN"]
        )
        self.after["moved.md"] = self.after.pop("old.md")
        self.assertIn("old.md", self.audit()["changed_paths"])
        self.assertTrue(self.audit()["legacy_errors"])
        self.spec["contracts"][0]["requires"] = ["UI"]
        catalog = dg.catalogue(self.policy, tree(self.after))
        self.assertEqual(
            dg.dependency_paths(catalog, ["RULE"]),
            {"RULE": ["RULE"], "UI": ["RULE", "UI"]},
        )

    def test_t08_authority_and_version_bind_scope(self):
        initial = self.audit()["groups"][0]["scope_digest"]
        self.after["care.md"] += " changed"
        self.assertNotEqual(initial, self.audit()["groups"][0]["scope_digest"])
        self.spec["version"] = "unknown"
        with self.assertRaisesRegex(ValueError, "version"):
            self.audit()

    def test_t09_t10_t11_t13_t21_t22_scope_identity_and_revocation(self):
        row = {
            "id": 8,
            "state": "APPROVED",
            "user": {"login": "human", "type": "User"},
            "commit_id": "head",
            "submitted_at": "2026-12-03T10:00:00Z",
            "body": "P17-DG digest",
        }

        def errors(rows, auth=None, perm="write", head="head", marker="P17-DG digest"):
            return review.review_errors(
                rows,
                {"human": perm},
                {"human": ["care"]} if auth is None else auth,
                "author",
                head,
                marker,
                ["care"],
            )

        self.assertEqual(errors([row]), [])
        for cases in [
            [],
            [dict(row, commit_id="old")],
            [dict(row, body="wrong hash")],
            [dict(row, user={"login": "author", "type": "User"})],
            [dict(row, user={"login": "human", "type": "Bot"})],
            [row, dict(row, id=9, state="DISMISSED")],
            [row, dict(row, id=9, state="CHANGES_REQUESTED")],
        ]:
            self.assertTrue(errors(cases))
        self.assertTrue(errors([row], auth={}))
        self.assertTrue(errors([row], perm="read"))
        self.assertTrue(errors([row], head="advanced"))
        self.assertTrue(errors([row], marker="P17-DG different-base"))
        self.after["CODEOWNERS"] += "proposed change"
        self.assertIn(
            "POLICY_MIGRATION_REQUIRED", self.audit()["groups"][0]["reason_codes"]
        )

    def test_t12_t24_migration_rollback_preserves_legacy_bytes(self):
        original = copy.deepcopy(self.receipts)
        before = self.audit()
        self.receipts["care"]["source_fingerprint"] = "old"
        r = self.audit()
        self.assertEqual(r["groups"][0]["legacy_state"], "STALE")
        self.assertFalse(r["release_authorized"])
        self.receipts = original
        self.assertEqual(self.audit(), before)

    def test_t14_t15_stale_index_or_repeat(self):
        self.after[STYLE] = self.before[STYLE].replace("12px", "13px")
        self.assertIn(
            "GRAPH_INDEX_STALE", self.audit(False)["groups"][0]["reason_codes"]
        )
        self.assertEqual(self.audit(), self.audit())
        self.assertFalse(dg.graph_integrity(None, "head", "not_checked"))

    def test_t16_history_and_active_document_remain_distinct(self):
        self.after["old.md"] += "rewrite"
        self.assertTrue(self.audit()["legacy_errors"])
        self.assertEqual(
            self.audit()["file_classes"]["care.md"]["class"], "active-authority"
        )
        self.assertEqual(
            self.audit()["file_classes"]["old.md"]["class"], "historical-record"
        )

    def test_t17_missing_duplicate_or_broken_authority(self):
        self.spec["contracts"][1]["requires"] = ["MISSING"]
        with self.assertRaisesRegex(ValueError, "unresolved"):
            self.audit()
        self.spec["contracts"][1]["requires"] = []
        self.groups[1]["document"] = "care.md"
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.audit()
        self.assertTrue(sync.local_links("care.md", "[guide](missing.md)", self.before))

    def test_t18_generated_page_tampering(self):
        with tempfile.TemporaryDirectory() as directory:
            index = Path(directory)
            for name in ["INDEX.md", "MODULES.md", "GRAPH_REPORT.md"]:
                (index / name).write_text("original")
            old = dg.page_hashes(index)
            (index / "MODULES.md").write_text("different")
            self.assertNotEqual(old, dg.page_hashes(index))

    def test_t19_checks_require_success_on_same_base_head(self):
        paths = review.REQUIRED | {
            ".github/workflows/deployment-gate.yml",
            ".github/workflows/amendment-contract-acceptance.yml",
        }
        runs = [
            {
                "id": i,
                "path": p,
                "head_sha": "h",
                "status": "completed",
                "conclusion": "success",
                "event": "pull_request",
                "head_repository": {"full_name": review.REPO},
                "pull_requests": [
                    {"number": 17, "base": {"sha": "b"}, "head": {"sha": "h"}}
                ],
            }
            for i, p in enumerate(sorted(paths), 1)
        ]
        self.assertEqual(review.check_runs(runs, "b", "h"), [])
        for status in ["cancelled", "skipped", "failure", "neutral", None]:
            self.assertEqual(
                review.check_runs(
                    runs + [dict(runs[0], id=99, conclusion=status)], "b", "h"
                ),
                [runs[0]["path"]],
            )
        self.assertEqual(len(review.check_runs(runs, "advanced", "h")), len(paths))
        self.assertEqual(review.check_runs(runs[1:], "b", "h"), [runs[0]["path"]])

    def test_t25_repeated_large_dependency_cycle(self):
        contracts = {str(i): {"requires": [str((i - 1) % 750)]} for i in range(750)}
        result = dg.dependency_paths(contracts, ["0"])
        self.assertEqual(len(result), 750)
        self.assertEqual(result, dg.dependency_paths(contracts, ["0"]))
