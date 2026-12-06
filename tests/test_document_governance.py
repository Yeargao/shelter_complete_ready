"""Shadow migration fixtures. Reviewer identities and platform decisions here are synthetic."""

import copy
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import sqlite3
import subprocess
import threading
import statistics
import time
import tracemalloc
import sys
import tempfile
import unittest
from unittest.mock import patch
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


    def test_dg_paired_development_workloads_and_large_diff_cost(self):
        # Source-informed fixture oracle; not a blind or independent review.
        # Compare the identical input through the legacy metadata evaluator and
        # legacy+shadow, including validation and deterministic report material.
        measurements = []
        def measure(call):
            reference = call()  # one untimed warm-up
            wall, cpu = [], []
            for _ in range(3):
                begin, cpu_begin = time.perf_counter(), time.process_time()
                result = call()
                wall.append((time.perf_counter() - begin) * 1000)
                cpu.append((time.process_time() - cpu_begin) * 1000)
                self.assertEqual(result, reference)
            tracemalloc.start()
            try:
                result = call()
                _, peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
            self.assertEqual(result, reference)
            return reference, {"wall_median_ms": round(statistics.median(wall), 3),
                               "cpu_median_ms": round(statistics.median(cpu), 3),
                               "python_peak_bytes": peak}

        scenarios = [
            ("no_change", set()), ("decorative_radius", {"ui"}),
            ("progress_only", set()), ("business_rule", {"care", "ui"}),
            ("hide_warning", {"care", "ui"}), ("unknown_dynamic", {"care", "ui"}),
            ("protected_history", {"care", "ui"}), ("governance_change", {"care", "ui"}),
            ("large_cyclic_diff", {"care", "ui"}),
        ]
        for name, expected in scenarios:
            with self.subTest(case=name):
                self.setUp()
                self.groups[1]["tests"] = ["ui.ts"]
                if name == "decorative_radius":
                    self.after[STYLE] = self.before[STYLE].replace("12px", "13px")
                elif name == "progress_only":
                    self.after["PROGRESS.md"] += "\nnew evidence"
                elif name == "business_rule":
                    self.after["safe.py"] = self.before["safe.py"].replace("True", "False")
                elif name == "hide_warning":
                    self.after[STYLE] += "button{display:none}"
                elif name == "unknown_dynamic":
                    self.after["dynamic.py"] = "dynamic()"
                elif name == "protected_history":
                    self.after["old.md"] += "\nrewrite"
                elif name == "governance_change":
                    self.after["CODEOWNERS"] = "new owners"
                elif name == "large_cyclic_diff":
                    # 256 contract cycle; 128 actual source modifications.
                    # One existing UI contract consumes the cycle transitively.
                    for i in range(256):
                        path = f"module_{i:03d}.py"
                        self.before[path] = "def work():\n    return 0\n"
                        self.after[path] = ("def work():\n    return 1\n" if i < 128
                                            else self.before[path])
                        self.groups[0]["sources"].append(path)
                        self.spec["contracts"].append({
                            "id": f"CHAIN.{i:03d}", "groups": ["care"], "authority_group": "care",
                            "source": path, "symbol": "work",
                            "requires": [f"CHAIN.{(i-1) % 256:03d}"],
                        })
                    self.spec["contracts"][1]["requires"].append("CHAIN.255")
                old, new = tree(self.before), tree(self.after)
                # Recompute only fixture baseline receipts, never actual project receipts.
                receipts = {g["id"]: {"reason": "fixture only", "document_blob": old[g["document"]][2],
                    "source_fingerprint": sync.digest(sync.source_rows(old, g["sources"]))}
                    for g in self.groups}

                def legacy():
                    return sync.evaluate("head", "base", self.policy, receipts, new, old, old)

                def candidate():
                    dg.symbol_names.cache_clear()
                    raw = legacy()
                    return dg.report_for(raw, self.policy, new, old,
                        lambda rev, path: (self.after if rev == "head" else self.before)[path],
                        graph_verified=True)

                before, baseline_cost = measure(legacy)
                after, candidate_cost = measure(candidate)
                old_required = {g["id"] for g in before["pending"]}
                nonreview = set(before["errors"]) - {
                    "critical document requires review: " + g["id"] for g in before["groups"]}
                if nonreview:
                    old_required = {g["id"] for g in before["groups"]}
                new_required = {g["group"] for g in after["operational_shadow"]["requirements"]
                                if g["route"] != "REUSE_SCOPE_REVIEW_CANDIDATE"}
                self.assertEqual(new_required, expected)
                self.assertEqual(after["legacy_errors"], before["errors"])
                self.assertFalse(after["release_authorized"])
                if name == "large_cyclic_diff":
                    self.assertEqual(len(before["changed"]), 128)
                    self.assertIn("UI", after["groups"][1]["affected_contracts"])
                measurements.append({
                    "case": name, "changed_paths": len(before["changed"]),
                    "contracts": len(self.spec["contracts"]),
                    "expected_nonreuse": sorted(expected),
                    "legacy_nonreuse": sorted(old_required),
                    "shadow_nonreuse": sorted(new_required),
                    "legacy_unsafe_reuse": len(expected - old_required),
                    "shadow_unsafe_reuse": len(expected - new_required),
                    "legacy_unrelated_review": len(old_required - expected),
                    "shadow_unrelated_review": len(new_required - expected),
                    "unknown_groups": sum(g["impact"] == "UNKNOWN" or
                                          "IMPACT_UNKNOWN" in g["reason_codes"] for g in after["groups"]),
                    "legacy": baseline_cost, "legacy_plus_shadow": candidate_cost,
                })
        self.assertEqual(sum(x["shadow_unsafe_reuse"] for x in measurements), 0)
        self.assertEqual(next(x["legacy_unrelated_review"] for x in measurements
                              if x["case"] == "decorative_radius"), 1)
        print("P17_DG_PAIRED_DEV " + json.dumps({
            "cases": len(measurements), "repeats": 3, "model_calls": 0, "gpu_calls": 0,
            "scope": "synthetic source-informed; not independent or historical false-positive proof",
            "measurements": measurements}, sort_keys=True))


class OwnerBootstrapShadowTest(unittest.TestCase):
    """Real OpenSSH signatures with disposable fixture keys, never owner keys."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.key = self.root / "key"
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f",
                        str(self.key)], check=True, capture_output=True)
        public = self.key.with_suffix(".pub").read_bytes().split()
        self.trust = b"owner " + b" ".join(public[:2]) + b"\n"
        self.pin = hashlib.sha256(self.trust).hexdigest()
        self.payload = {
            "kind": "owner-policy-migration", "repo": review.REPO,
            "pr": review.PR, "base": "a" * 40, "head": "b" * 40,
            "policy_version": "p17-dg/v2-candidate", "policy_digest": "c" * 64,
            "scope_digest": "d" * 64, "evidence_digest": "e" * 64,
            "nonce": "f" * 64, "issued_at": 100, "expires_at": 200,
        }
        message = self.root / "message"
        message.write_bytes(review.owner_bootstrap_message(self.payload))
        subprocess.run(["ssh-keygen", "-Y", "sign", "-f", str(self.key),
                        "-n", review.OWNER_BOOTSTRAP_NAMESPACE, str(message)],
                       check=True, capture_output=True)
        self.signature = message.with_suffix(".sig").read_bytes()

    def verify(self, payload=None, signature=None, **overrides):
        args = {"expected": self.payload, "allowed_signers": self.trust,
                "trusted_signers_sha256": self.pin, "now": 150,
                "consumed_nonces": frozenset()}
        args.update(overrides)
        return review.owner_bootstrap_errors(
            self.payload if payload is None else payload,
            self.signature if signature is None else signature, **args)

    def test_owner_real_signature_and_canonical_order(self):
        self.assertEqual(self.verify(), [])
        self.assertEqual(self.verify(dict(reversed(list(self.payload.items())))), [])

    def test_owner_wrong_binding_and_tampered_signed_payload(self):
        for key, value in [("head", "0" * 40), ("base", "1" * 40),
                           ("scope_digest", "2" * 64), ("evidence_digest", "3" * 64),
                           ("policy_digest", "4" * 64), ("nonce", "5" * 64),
                           ("policy_version", "other")]:
            with self.subTest(key=key):
                changed = dict(self.payload, **{key: value})
                self.assertEqual(self.verify(changed), ["OWNER_BINDING_INVALID"])
                self.assertEqual(self.verify(changed, expected=changed),
                                 ["OWNER_SIGNATURE_INVALID"])
        self.assertEqual(self.verify(dict(self.payload, pr=True)), ["OWNER_BINDING_INVALID"])
        self.assertEqual(self.verify(dict(self.payload, research_approved=True)),
                         ["OWNER_BINDING_INVALID"])

    def test_owner_forged_signature_and_untrusted_signer(self):
        self.assertEqual(self.verify(signature=b"fake"), ["OWNER_SIGNATURE_INVALID"])
        self.assertEqual(self.verify(allowed_signers=b"owner fake"),
                         ["OWNER_TRUST_ROOT_UNVERIFIED"])
        self.assertEqual(self.verify(trusted_signers_sha256="0" * 64),
                         ["OWNER_TRUST_ROOT_UNVERIFIED"])
        other = self.root / "other"
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f",
                        str(other)], check=True, capture_output=True)
        public = other.with_suffix(".pub").read_bytes().split()
        trust = b"owner " + b" ".join(public[:2]) + b"\n"
        self.assertEqual(self.verify(allowed_signers=trust,
                                      trusted_signers_sha256=hashlib.sha256(trust).hexdigest()),
                         ["OWNER_SIGNATURE_INVALID"])

    def test_owner_expiry_replay_and_missing_ledger(self):
        self.assertEqual(self.verify(now=200), ["OWNER_ATTESTATION_EXPIRED"])
        self.assertEqual(self.verify(now=99), ["OWNER_ATTESTATION_EXPIRED"])
        self.assertEqual(self.verify(consumed_nonces={self.payload["nonce"]}),
                         ["OWNER_NONCE_REPLAY"])
        self.assertEqual(self.verify(consumed_nonces=None),
                         ["OWNER_REPLAY_LEDGER_UNAVAILABLE"])

    def sign_payload(self, payload, name):
        message = self.root / name
        message.write_bytes(review.owner_bootstrap_message(payload))
        subprocess.run(["ssh-keygen", "-Y", "sign", "-f", str(self.key),
                        "-n", review.OWNER_BOOTSTRAP_NAMESPACE, str(message)],
                       check=True, capture_output=True)
        return message.with_suffix(".sig").read_bytes()

    def ledger(self):
        path = self.root / "owner-shadow.sqlite"
        db = sqlite3.connect(path)
        self.addCleanup(db.close)
        review.init_owner_shadow_ledger(db, policy_digest="0" * 64, signer_pin=self.pin)
        return path, db

    def issue(self, db, payload=None):
        return review.issue_owner_shadow_challenge(
            db, self.payload if payload is None else payload, signer_pin=self.pin, now=150)

    def consume(self, db, payload=None, signature=None, now=150, **overrides):
        payload = self.payload if payload is None else payload
        args = dict(expected=payload, allowed_signers=self.trust,
                    signer_pin=self.pin, now=now)
        args.update(overrides)
        return review.consume_owner_shadow_challenge(
            db, payload, self.signature if signature is None else signature, **args)

    def test_owner_ledger_concurrent_consume_and_history(self):
        path, db = self.ledger()
        self.assertEqual(self.issue(db), [])
        barrier = threading.Barrier(2)
        def worker():
            with sqlite3.connect(path, timeout=15) as connection:
                barrier.wait(timeout=10)
                return self.consume(connection)
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: worker(), range(2)))
        self.assertCountEqual(results, [[], ["OWNER_NONCE_REPLAY"]])
        self.assertEqual(db.execute("SELECT active,epoch FROM owner_state").fetchone(),
                         (self.payload["policy_digest"], 1))
        self.assertEqual(db.execute(
            "SELECT event FROM owner_history ORDER BY seq").fetchall(),
            [("enrolled",), ("issued",), ("owner-policy-migration",)])
        with self.assertRaises(ValueError):
            review.init_owner_shadow_ledger(db, policy_digest="1" * 64, signer_pin=self.pin)

    def test_owner_ledger_revoked_expired_unissued_and_untrusted(self):
        _, db = self.ledger()
        self.assertEqual(self.consume(db), ["OWNER_CHALLENGE_UNKNOWN"])
        self.assertEqual(self.issue(db), [])
        self.assertEqual(self.consume(db, now=200), ["OWNER_ATTESTATION_EXPIRED"])
        self.assertEqual(self.consume(db, signer_pin="1" * 64), ["OWNER_LEDGER_UNAVAILABLE"])
        self.assertEqual(self.consume(db, signature=b"forged"), ["OWNER_SIGNATURE_INVALID"])
        self.assertEqual(review.revoke_owner_shadow_challenge(
            db, self.payload["nonce"], signer_pin=self.pin, now=150), [])
        self.assertEqual(self.consume(db), ["OWNER_CHALLENGE_REVOKED"])
        self.assertEqual(self.issue(db), ["OWNER_NONCE_REPLAY"])
        self.assertEqual(db.execute("SELECT epoch FROM owner_state").fetchone(), (0,))

    def test_owner_ledger_stale_challenge_and_signed_rollback(self):
        _, db = self.ledger()
        stale = dict(self.payload, nonce="1" * 64, policy_digest="2" * 64)
        self.assertEqual(self.issue(db, stale), [])
        self.assertEqual(self.issue(db), [])
        self.assertEqual(self.consume(db), [])
        self.assertEqual(self.consume(db, stale, self.sign_payload(stale, "stale")),
                         ["OWNER_CHALLENGE_STALE"])
        rollback = dict(self.payload, kind="owner-policy-rollback",
                        nonce="3" * 64, policy_digest="0" * 64)
        invalid = dict(rollback, policy_digest="4" * 64)
        self.assertEqual(self.issue(db, invalid), ["OWNER_CHALLENGE_INVALID"])
        self.assertEqual(self.issue(db, rollback), [])
        self.assertEqual(self.consume(db, rollback), ["OWNER_SIGNATURE_INVALID"])
        signed = self.sign_payload(rollback, "rollback")
        self.assertEqual(self.consume(db, rollback, signed), [])
        self.assertEqual(self.consume(db, rollback, signed), ["OWNER_NONCE_REPLAY"])
        self.assertEqual(db.execute("SELECT active,previous,epoch FROM owner_state").fetchone(),
                         ("0" * 64, None, 2))
        self.assertEqual(db.execute(
            "SELECT event,nonce FROM owner_history ORDER BY seq").fetchall(),
            [("enrolled", None), ("issued", stale["nonce"]),
             ("issued", self.payload["nonce"]),
             ("owner-policy-migration", self.payload["nonce"]),
             ("issued", rollback["nonce"]),
             ("owner-policy-rollback", rollback["nonce"])])

    def test_owner_ledger_transaction_failure_rolls_back_every_write(self):
        _, db = self.ledger()
        self.assertEqual(self.issue(db), [])
        db.execute("""CREATE TRIGGER fail_history BEFORE INSERT ON owner_history
                      WHEN NEW.event='owner-policy-migration'
                      BEGIN SELECT RAISE(ABORT,'fixture'); END""")
        db.commit()
        self.assertEqual(self.consume(db), ["OWNER_LEDGER_UNAVAILABLE"])
        self.assertEqual(db.execute("SELECT status FROM owner_challenge").fetchone(),
                         ("pending",))
        self.assertEqual(db.execute("SELECT epoch FROM owner_state").fetchone(), (0,))
        self.assertEqual(db.execute("SELECT count(*) FROM owner_history").fetchone(), (2,))
        db.execute("DROP TRIGGER fail_history")
        db.commit()
        self.assertEqual(self.consume(db), [])

    def test_owner_challenge_rejects_invalid_binding_before_storage(self):
        _, db = self.ledger()
        for key, value in [("base", "wrong"), ("scope_digest", []),
                           ("policy_version", "bad version"), ("pr", True),
                           ("issued_at", False), ("expires_at", 90000)]:
            with self.subTest(key=key):
                malformed = dict(self.payload, **{key: value})
                self.assertEqual(self.issue(db, malformed), ["OWNER_CHALLENGE_INVALID"])
                self.assertTrue(self.consume(db, malformed))
        self.assertEqual(db.execute("SELECT count(*) FROM owner_challenge").fetchone(), (0,))
        self.assertEqual(db.execute("SELECT count(*) FROM owner_history").fetchone(), (1,))

    def test_graphify_p17_exact_dispatch_preserves_existing_publication_gate(self):
        workflow = (ROOT / ".github/workflows/graphify-index.yml").read_text()
        predicate = "(github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/p17/gui-local-rescheduling')"
        self.assertEqual(workflow.count(predicate), 5)
        self.assertIn("branches: [main, 'improve/**', 'codex/shelter-inference']", workflow)
        self.assertNotIn("'p17/**'", workflow)
        self.assertNotIn("'codex/**'", workflow)
        publish = workflow.split("\n  publish:\n", 1)[1]
        self.assertIn("needs: build", publish)
        self.assertIn('test "$GITHUB_EVENT_NAME" = workflow_dispatch', publish)
        self.assertIn('verify || rc=$?', publish)
        self.assertIn('--revision "$remote_sha" --index "$RUNNER_TEMP/index" --expected-branch "$branch" --expected-pr 17', publish)
        self.assertIn('--output "$RUNNER_TEMP/p17-publish-audit.json" --operational-check', publish)
        self.assertIn('test "$(git ls-remote --exit-code origin refs/heads/main | cut -f1)" = "$base"', publish)
        self.assertIn('git push origin "HEAD:refs/heads/$branch"', publish)
        self.assertNotIn("--force", publish)

    def test_graphify_codex_exact_branch_publication_gate(self):
        workflow = (ROOT / ".github/workflows/graphify-index.yml").read_text()
        publish = workflow.split("\n  publish:\n", 1)[1]
        self.assertIn("github.ref == 'refs/heads/codex/shelter-inference'", publish)
        self.assertNotIn("startsWith(github.ref, 'refs/heads/codex/')", publish)
        self.assertNotIn("github.ref == 'refs/heads/main'", publish)
        self.assertIn('improve/*|codex/shelter-inference) ;;', publish)
        self.assertIn('if [ "$branch" = codex/shelter-inference ]; then', publish)
        self.assertIn('--revision "$remote_sha" --index "$RUNNER_TEMP/index" --expected-branch "$branch" --expected-pr 28', publish)
        self.assertIn('--output "$RUNNER_TEMP/codex-publish-audit.json" --operational-check', publish)
        self.assertIn('test "$(git ls-remote --exit-code origin refs/heads/main | cut -f1)" = "$base"', publish)
        self.assertIn('git push origin "HEAD:refs/heads/$branch"', publish)
        self.assertNotIn("--force", publish)

    def test_owner_classic_protection_requires_exact_app_identity(self):
        protection = {
            "enforce_admins": {"enabled": True},
            "allow_force_pushes": {"enabled": False},
            "allow_deletions": {"enabled": False},
            "required_status_checks": {"strict": True, "checks": [
                {"context": "owner-governance", "app_id": 42},
                {"context": "consistency", "app_id": 15368},
            ]},
            "required_pull_request_reviews": {
                "bypass_pull_request_allowances": {"users": [], "teams": [], "apps": []}
            },
        }
        def inspect(value=protection, **overrides):
            return review.inspect_owner_branch_protection(value, **(
                {"context": "owner-governance", "app_id": 42} | overrides))
        result = inspect()
        self.assertEqual(result["errors"], [])
        self.assertTrue(result["classic_protection_matches"])
        self.assertFalse(result["release_authorized"])
        self.assertFalse(result["review_accepted"])
        self.assertTrue(result["ruleset_review_required"])
        for wrong in (None, -1, 43, True, "42"):
            changed = copy.deepcopy(protection)
            changed["required_status_checks"]["checks"][0]["app_id"] = wrong
            self.assertFalse(inspect(changed)["classic_protection_matches"])
        self.assertFalse(inspect(app_id=-1)["classic_protection_matches"])
        self.assertFalse(inspect(context="consistency")["classic_protection_matches"])
        for checks in ([], None, [{"context": "owner-governance", "app_id": 42}] * 2):
            changed = copy.deepcopy(protection)
            changed["required_status_checks"]["checks"] = checks
            self.assertFalse(inspect(changed)["classic_protection_matches"])
        changed = copy.deepcopy(protection)
        del changed["required_status_checks"]["checks"]
        changed["required_status_checks"]["contexts"] = ["owner-governance"]
        self.assertFalse(inspect(changed)["classic_protection_matches"])

    def test_owner_classic_protection_denies_missing_enforcement_or_bypass(self):
        protection = {
            "enforce_admins": {"enabled": True},
            "allow_force_pushes": {"enabled": False},
            "allow_deletions": {"enabled": False},
            "required_status_checks": {"strict": True, "checks": [
                {"context": "owner-governance", "app_id": 42}]},
            "required_pull_request_reviews": {
                "bypass_pull_request_allowances": {"users": [], "teams": [], "apps": []}
            },
        }
        for section in protection:
            changed = copy.deepcopy(protection)
            del changed[section]
            result = review.inspect_owner_branch_protection(
                changed, context="owner-governance", app_id=42)
            self.assertFalse(result["classic_protection_matches"], section)
        for section in ("enforce_admins", "allow_force_pushes", "allow_deletions"):
            changed = copy.deepcopy(protection)
            changed[section]["enabled"] = not changed[section]["enabled"]
            self.assertFalse(review.inspect_owner_branch_protection(
                changed, context="owner-governance", app_id=42)["classic_protection_matches"])
        for kind in ("users", "teams", "apps"):
            for value in (None, [{"id": 123}]):
                changed = copy.deepcopy(protection)
                changed["required_pull_request_reviews"]["bypass_pull_request_allowances"][kind] = value
                self.assertFalse(review.inspect_owner_branch_protection(
                    changed, context="owner-governance", app_id=42)["classic_protection_matches"])
        changed = copy.deepcopy(protection)
        changed["required_status_checks"]["strict"] = False
        self.assertFalse(review.inspect_owner_branch_protection(
            changed, context="owner-governance", app_id=42)["classic_protection_matches"])
        self.assertFalse(review.inspect_owner_branch_protection(
            None, context="owner-governance", app_id=42)["classic_protection_matches"])

    def test_job_evidence_exact_attempt_and_expected_offline_skip(self):
        contract = review.job_contract()
        self.assertEqual(set(contract), review.REQUIRED | {
            ".github/workflows/deployment-gate.yml",
            ".github/workflows/amendment-contract-acceptance.yml"})
        self.assertEqual(sum(len(jobs) for jobs in contract.values()), 37)
        self.assertEqual(sum(c == "skipped" for jobs in contract.values()
                             for c in jobs.values()), 3)
        expected = contract[".github/workflows/chat-agent-regression.yml"]
        run = {"id": 17, "head_sha": "h", "run_attempt": 2}
        rows = [{"id": i, "name": n, "head_sha": "h", "run_id": 17,
                 "run_attempt": 2, "status": "completed", "conclusion": c}
                for i, (n, c) in enumerate(expected.items(), 1)]
        def check(items, total=None):
            return review.check_job_evidence(run, {
                "jobs": items, "total_count": len(items) if total is None else total},
                expected, "h")
        self.assertEqual(check(rows), [])
        self.assertTrue(check(rows, 99))
        self.assertTrue(check(rows[:-1]))
        self.assertTrue(check(rows + [dict(rows[0])]))
        for field, value in [("run_attempt", 1), ("run_id", 99), ("head_sha", "old"),
                             ("status", "in_progress"), ("conclusion", "skipped")]:
            self.assertTrue(check([dict(rows[0], **{field: value})] + rows[1:]))
        self.assertTrue(check(rows[:-1] + [dict(rows[-1], conclusion="success")]))
        self.assertTrue(check(rows + [dict(rows[0], id=99, name="unexpected")]))
        self.assertTrue(check([dict(rows[0], id=rows[1]["id"])] + rows[1:]))

    def test_inventory_recheck_detects_attempt_changes(self):
        path = ".github/workflows/document-consistency.yml"
        run = {"id": 15, "path": path, "head_sha": "h", "run_attempt": 1,
               "status": "completed", "conclusion": "success", "event": "pull_request",
               "head_repository": {"full_name": review.REPO},
               "pull_requests": [{"number": 17, "head": {"sha": "h"},
                                  "base": {"sha": "b"}}]}
        initial = review.run_inventory_binding([run], "b", "h")
        self.assertNotEqual(initial, review.run_inventory_binding(
            [dict(run, run_attempt=2, status="in_progress", conclusion=None)], "b", "h"))
        self.assertNotEqual(initial, review.run_inventory_binding(
            [run, dict(run, id=16, status="queued", conclusion=None)], "b", "h"))
        self.assertEqual(initial, review.run_inventory_binding(
            [run, dict(run, id=14)], "b", "h"))

    def test_graphify_p17_publisher_pins_build_base_and_full_history(self):
        workflow = (ROOT / ".github/workflows/graphify-index.yml").read_text()
        publish = workflow.split("\n  publish:\n", 1)[1]
        self.assertIn("git fetch --unshallow --no-tags origin", publish)
        self.assertIn('.base == $base and .revision == $head', publish)
        self.assertIn('.governance.graph_verified == true', publish)
        self.assertIn('(.operational_errors | type == "array" and length == 0)', publish)
        self.assertNotIn('Prepare unsigned P17 Owner review packet', workflow)
        self.assertIn('test -s "$RUNNER_TEMP/p17-build-audit/retrieval-comparison.json"', publish)

    def scope_payload(self, **overrides):
        payload = dict(self.payload, kind="owner-document-review", group="care",
                       policy_digest="0" * 64)
        payload.update(overrides)
        return payload

    def scope_sign(self, payload, name, namespace=None):
        message = self.root / name
        message.write_bytes(review.owner_bootstrap_message(payload))
        subprocess.run(["ssh-keygen", "-Y", "sign", "-f", str(self.key),
                        "-n", namespace or review.OWNER_SCOPE_NAMESPACE, str(message)],
                       check=True, capture_output=True)
        return message.with_suffix(".sig").read_bytes()

    def scope_status(self, db, payload, **overrides):
        args = {key: payload[key] for key in ("group", "policy_version", "policy_digest",
                                              "scope_digest", "evidence_digest")}
        args["signer_pin"] = self.pin
        args.update(overrides)
        return review.owner_scope_receipt_status(db, **args)

    def test_owner_scope_receipt_bound_to_content_not_unrelated_head(self):
        _, db = self.ledger()
        scope = self.scope_payload()
        self.assertEqual(self.issue(db, scope), [])
        sig = self.scope_sign(scope, "scope")
        self.assertEqual(self.consume(db, scope, sig), [])
        self.assertEqual(self.consume(db, scope, sig), ["OWNER_NONCE_REPLAY"])
        self.assertEqual(db.execute("SELECT active,epoch FROM owner_state").fetchone(),
                         ("0" * 64, 0))
        self.assertEqual(self.scope_status(db, scope), "OWNER_SCOPE_REVIEW_RECORDED")
        self.assertEqual(self.scope_status(db, dict(scope, head="9" * 40)),
                         "OWNER_SCOPE_REVIEW_RECORDED")
        for key, value in [("scope_digest", "1" * 64), ("evidence_digest", "2" * 64),
                           ("policy_version", "different")]:
            self.assertEqual(self.scope_status(db, scope, **{key: value}), "OWNER_SCOPE_STALE")
        self.assertEqual(self.scope_status(db, scope, group="n3"),
                         "OWNER_SCOPE_REVIEW_REQUIRED")

    def test_owner_scope_no_cross_domain_or_expired_ingestion(self):
        _, db = self.ledger()
        scope = self.scope_payload()
        self.assertEqual(self.issue(db, scope), [])
        wrong = self.scope_sign(scope, "wrong-domain", review.OWNER_BOOTSTRAP_NAMESPACE)
        self.assertEqual(self.consume(db, scope, wrong), ["OWNER_SIGNATURE_INVALID"])
        sig = self.scope_sign(scope, "valid-domain")
        self.assertEqual(self.consume(db, scope, sig, now=200), ["OWNER_ATTESTATION_EXPIRED"])
        self.assertEqual(self.scope_status(db, scope), "OWNER_SCOPE_REVIEW_REQUIRED")
        self.assertEqual(review.owner_bootstrap_errors(
            scope, sig, expected=scope, allowed_signers=self.trust,
            trusted_signers_sha256=self.pin, now=150, consumed_nonces=frozenset()),
            ["OWNER_BINDING_INVALID"])
        self.assertEqual(self.consume(db, scope, sig, expected=dict(scope, group="n3")),
                         ["OWNER_BINDING_INVALID"])
        self.assertEqual(self.consume(db, scope, sig), [])

    def test_owner_scope_revoked_latest_never_resurrects_old_receipt(self):
        _, db = self.ledger()
        first = self.scope_payload()
        second = self.scope_payload(nonce="1" * 64, scope_digest="2" * 64)
        for i, payload in enumerate([first, second]):
            self.assertEqual(self.issue(db, payload), [])
            self.assertEqual(self.consume(db, payload, self.scope_sign(payload, f"receipt-{i}")), [])
        self.assertEqual(self.scope_status(db, first), "OWNER_SCOPE_STALE")
        self.assertEqual(review.revoke_owner_scope_receipt(
            db, second["nonce"], signer_pin=self.pin, now=150), [])
        self.assertEqual(self.scope_status(db, first), "OWNER_SCOPE_REVOKED")
        self.assertEqual(self.scope_status(db, second), "OWNER_SCOPE_REVOKED")
        self.assertEqual(db.execute("SELECT count(*) FROM owner_scope_review").fetchone(), (2,))

    def test_owner_scope_policy_epoch_and_atomic_failure(self):
        _, db = self.ledger()
        scope = self.scope_payload(nonce="1" * 64)
        self.assertEqual(self.issue(db, scope), [])
        sig = self.scope_sign(scope, "atomic")
        db.execute("""CREATE TRIGGER fail_scope BEFORE INSERT ON owner_scope_review
                      BEGIN SELECT RAISE(ABORT,'fixture'); END""")
        db.commit()
        self.assertEqual(self.consume(db, scope, sig), ["OWNER_LEDGER_UNAVAILABLE"])
        self.assertEqual(self.scope_status(db, scope), "OWNER_SCOPE_REVIEW_REQUIRED")
        self.assertEqual(db.execute("SELECT status FROM owner_challenge").fetchone(), ("pending",))
        db.execute("DROP TRIGGER fail_scope")
        db.commit()
        self.assertEqual(self.consume(db, scope, sig), [])
        self.assertEqual(self.issue(db), [])
        self.assertEqual(self.consume(db), [])
        self.assertEqual(self.scope_status(db, scope), "OWNER_SCOPE_POLICY_STALE")
        rollback = dict(self.payload, kind="owner-policy-rollback",
                        nonce="3" * 64, policy_digest="0" * 64)
        self.assertEqual(self.issue(db, rollback), [])
        self.assertEqual(self.consume(db, rollback, self.sign_payload(rollback, "back")), [])
        self.assertEqual(self.scope_status(db, scope), "OWNER_SCOPE_REVIEW_REQUIRED")

    def test_scope_pending_challenges_invalidated_by_new_review_and_revocation(self):
        _, db = self.ledger()
        old = self.scope_payload(nonce="1" * 64)
        newer = self.scope_payload(nonce="2" * 64, scope_digest="3" * 64)
        self.assertEqual(self.issue(db, old), [])
        self.assertEqual(self.issue(db, newer), [])
        self.assertEqual(self.consume(db, newer, self.scope_sign(newer, "newer")), [])
        self.assertEqual(self.consume(db, old, self.scope_sign(old, "older")),
                         ["OWNER_CHALLENGE_STALE"])
        pending = self.scope_payload(nonce="4" * 64)
        self.assertEqual(self.issue(db, pending), [])
        self.assertEqual(review.revoke_owner_scope_receipt(
            db, newer["nonce"], signer_pin=self.pin, now=150), [])
        self.assertEqual(self.consume(db, pending, self.scope_sign(pending, "pending")),
                         ["OWNER_CHALLENGE_STALE"])
        self.assertEqual(self.scope_status(db, newer), "OWNER_SCOPE_REVOKED")


    def anchor(self, db, factory=sqlite3.Connection):
        path = self.root / "independent-anchor.sqlite"
        anchor = sqlite3.connect(path, factory=factory)
        self.addCleanup(anchor.close)
        review.init_owner_rollback_anchor(db, anchor, signer_pin=self.pin)
        return path, anchor

    def anchored_issue(self, db, anchor, payload=None):
        return review.issue_owner_shadow_challenge(
            db, self.payload if payload is None else payload,
            signer_pin=self.pin, now=150, anchor_db=anchor)

    def anchored_status(self, db, anchor, payload):
        fields = {key: payload[key] for key in ("group", "policy_version", "policy_digest",
                                               "scope_digest", "evidence_digest")}
        return review.owner_anchored_scope_receipt_status(
            db, anchor, signer_pin=self.pin, **fields)

    def test_external_anchor_detects_restored_pending_nonce_and_tamper(self):
        _, db = self.ledger()
        _, anchor = self.anchor(db)
        self.assertEqual(self.anchored_issue(db, anchor), [])
        with sqlite3.connect(self.root / "old.sqlite") as old:
            db.backup(old)
            self.assertEqual(self.consume(db, anchor_db=anchor), [])
            self.assertEqual(anchor.execute("SELECT count(*) FROM owner_anchor_checkpoint").fetchone(), (3,))
            # This restores an authentic old ledger with a valid unused signed
            # challenge. The separate current anchor must prevent replay.
            old.backup(db)
            before = review.owner_ledger_digest(db)
            self.assertEqual(self.consume(db, anchor_db=anchor), ["OWNER_LEDGER_ROLLBACK_OR_TAMPER"])
            self.assertEqual(review.owner_ledger_digest(db), before)
            self.assertEqual(anchor.execute("SELECT count(*) FROM owner_anchor_checkpoint").fetchone(), (3,))
            self.assertEqual(self.anchored_status(db, anchor, self.scope_payload()), "OWNER_LEDGER_ROLLBACK_OR_TAMPER")
            with self.assertRaisesRegex(ValueError, "GENESIS"):
                review.init_owner_rollback_anchor(db, anchor, signer_pin=self.pin)

    def test_external_anchor_refuses_same_store_and_late_enrollment(self):
        path, db = self.ledger()
        with self.assertRaisesRegex(ValueError, "NOT_SEPARATE"):
            review.init_owner_rollback_anchor(db, db, signer_pin=self.pin)
        with sqlite3.connect(path) as alias:
            with self.assertRaisesRegex(ValueError, "NOT_SEPARATE"):
                review.init_owner_rollback_anchor(db, alias, signer_pin=self.pin)
        self.assertEqual(self.issue(db), [])
        with sqlite3.connect(self.root / "late.sqlite") as late:
            with self.assertRaisesRegex(ValueError, "GENESIS"):
                review.init_owner_rollback_anchor(db, late, signer_pin=self.pin)
            self.assertEqual(late.execute("SELECT count(*) FROM sqlite_master WHERE type='table'").fetchone(), (0,))

    def test_external_anchor_scope_revocation_and_signer_kill_switch(self):
        _, db = self.ledger()
        _, anchor = self.anchor(db)
        scope = self.scope_payload()
        self.assertEqual(self.anchored_issue(db, anchor, scope), [])
        sig = self.scope_sign(scope, "anchor-scope")
        self.assertEqual(self.consume(db, scope, sig, anchor_db=anchor), [])
        self.assertEqual(self.anchored_status(db, anchor, scope), "OWNER_SCOPE_REVIEW_RECORDED")
        self.assertEqual(review.revoke_owner_scope_receipt(
            db, scope["nonce"], signer_pin=self.pin, now=150, anchor_db=anchor), [])
        self.assertEqual(self.anchored_status(db, anchor, scope), "OWNER_SCOPE_REVOKED")
        pending = self.scope_payload(nonce="4" * 64)
        self.assertEqual(self.anchored_issue(db, anchor, pending), [])
        self.assertEqual(review.owner_anchor_revoke_signer(anchor, signer_pin="1" * 64),
                         ["OWNER_TRUST_ROOT_UNVERIFIED"])
        self.assertEqual(review.owner_anchor_revoke_signer(anchor, signer_pin=self.pin), [])
        before = review.owner_ledger_digest(db)
        self.assertEqual(self.consume(db, pending, self.scope_sign(pending, "pending-anchor"),
                                      anchor_db=anchor), ["OWNER_SIGNER_REVOKED"])
        self.assertEqual(self.anchored_status(db, anchor, scope), "OWNER_SIGNER_REVOKED")
        self.assertEqual(self.anchored_issue(db, anchor, dict(pending, nonce="8" * 64)),
                         ["OWNER_SIGNER_REVOKED"])
        self.assertEqual(review.owner_ledger_digest(db), before)
        self.assertEqual(anchor.execute("SELECT event,disabled FROM owner_anchor_checkpoint ORDER BY seq").fetchall(),
                         [("enrolled", 0), ("advanced", 0), ("advanced", 0),
                          ("advanced", 0), ("advanced", 0), ("signer-revoked", 1)])

    def test_external_anchor_rejects_temp_checkpoint_hiding_revocation(self):
        _, db = self.ledger()
        _, anchor = self.anchor(db)
        scope = self.scope_payload()
        self.assertEqual(self.anchored_issue(db, anchor, scope), [])
        self.assertEqual(self.consume(db, scope, self.scope_sign(scope, "temp-anchor"),
                                      anchor_db=anchor), [])
        self.assertEqual(self.anchored_status(db, anchor, scope), "OWNER_SCOPE_REVIEW_RECORDED")
        # Preserve an authentic, earlier enabled checkpoint in TEMP.
        anchor.execute("CREATE TEMP TABLE owner_anchor_checkpoint AS "
                       "SELECT * FROM main.owner_anchor_checkpoint")
        anchor.commit()
        self.assertEqual(review.owner_anchor_revoke_signer(anchor, signer_pin=self.pin),
                         ["OWNER_ANCHOR_UNAVAILABLE"])
        self.assertEqual(anchor.execute("SELECT MAX(disabled) FROM main.owner_anchor_checkpoint").fetchone(), (0,))
        anchor.execute("DROP TABLE temp.owner_anchor_checkpoint")
        anchor.commit()
        self.assertEqual(review.owner_anchor_revoke_signer(anchor, signer_pin=self.pin), [])
        anchor.execute("CREATE TEMP TABLE owner_anchor_checkpoint AS "
                       "SELECT * FROM main.owner_anchor_checkpoint WHERE disabled=0")
        anchor.commit()
        before = review.owner_ledger_digest(db)
        self.assertEqual(self.anchored_status(db, anchor, scope), "OWNER_ANCHOR_UNAVAILABLE")
        self.assertEqual(self.anchored_issue(db, anchor, dict(scope, nonce="8" * 64)),
                         ["OWNER_ANCHOR_UNAVAILABLE"])
        self.assertEqual(review.owner_ledger_digest(db), before)
        self.assertEqual(anchor.execute("SELECT MAX(disabled) FROM main.owner_anchor_checkpoint").fetchone(), (1,))
        anchor.execute("DROP TABLE temp.owner_anchor_checkpoint")
        anchor.commit()
        self.assertEqual(self.anchored_status(db, anchor, scope), "OWNER_SIGNER_REVOKED")

    def test_external_anchor_rejects_temp_ledger_and_attached_stores(self):
        _, db = self.ledger()
        _, anchor = self.anchor(db)
        before = review.owner_ledger_digest(db)
        db.execute("CREATE TEMP TABLE owner_state AS SELECT * FROM main.owner_state")
        db.commit()
        self.assertEqual(self.anchored_issue(db, anchor), ["OWNER_ANCHOR_UNAVAILABLE"])
        self.assertEqual(self.anchored_status(db, anchor, self.scope_payload()),
                         "OWNER_ANCHOR_UNAVAILABLE")
        db.execute("DROP TABLE temp.owner_state")
        db.commit()
        self.assertEqual(review.owner_ledger_digest(db), before)
        anchor.execute("ATTACH DATABASE ':memory:' AS other")
        self.assertEqual(review.owner_anchor_revoke_signer(anchor, signer_pin=self.pin),
                         ["OWNER_ANCHOR_UNAVAILABLE"])
        self.assertEqual(self.anchored_issue(db, anchor), ["OWNER_ANCHOR_UNAVAILABLE"])
        anchor.execute("DETACH DATABASE other")
        self.assertEqual(self.anchored_issue(db, anchor), [])
        with sqlite3.connect(":memory:") as volatile:
            self.assertEqual(review.owner_anchor_revoke_signer(volatile, signer_pin=self.pin),
                             ["OWNER_ANCHOR_UNAVAILABLE"])

    def rotation_fixture(self, db, anchor, *, old_pin=None, new_pin=None, nonce="9" * 64):
        state = db.execute("SELECT active,epoch FROM owner_state").fetchone()
        seq, digest = anchor.execute("SELECT seq,ledger_digest FROM owner_anchor_checkpoint "
                                     "ORDER BY seq DESC LIMIT 1").fetchone()
        return {"kind": "owner-key-rotation", "repo": review.REPO, "pr": review.PR,
                "policy_digest": state[0], "ledger_digest": digest, "epoch": state[1],
                "anchor_seq": seq, "old_pin": old_pin or self.pin, "new_pin": new_pin,
                "nonce": nonce, "issued_at": 100, "expires_at": 200}

    def rotation_key(self):
        key = self.root / "next-key"
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)],
                       check=True, capture_output=True)
        trust = b"owner " + b" ".join(key.with_suffix(".pub").read_bytes().split()[:2]) + b"\n"
        return key, trust, hashlib.sha256(trust).hexdigest()

    def rotation_sign(self, key, payload, name):
        message = self.root / name
        message.write_bytes(review.owner_bootstrap_message(payload))
        subprocess.run(["ssh-keygen", "-Y", "sign", "-f", str(key),
                        "-n", review.OWNER_ROTATION_NAMESPACE, str(message)],
                       check=True, capture_output=True)
        return message.with_suffix(".sig").read_bytes()

    def test_owner_planned_rotation_invalidates_prior_epoch_and_rejects_retired_key(self):
        _, db = self.ledger()
        _, anchor = self.anchor(db)
        scope = self.scope_payload()
        self.assertEqual(self.anchored_issue(db, anchor, scope), [])
        self.assertEqual(self.consume(db, scope, self.scope_sign(scope, "before-rotation"),
                                      anchor_db=anchor), [])
        pending = dict(scope, nonce="8" * 64)
        self.assertEqual(self.anchored_issue(db, anchor, pending), [])
        key, trust, pin = self.rotation_key()
        payload = self.rotation_fixture(db, anchor, new_pin=pin)
        old_sig = self.rotation_sign(self.key, payload, "rotate-old")
        new_sig = self.rotation_sign(key, payload, "rotate-new")
        args = dict(expected=payload, old_signers=self.trust, new_signers=trust,
                    signer_pin=self.pin, next_signer_pin=pin, now=150)
        self.assertEqual(review.rotate_owner_shadow_signer(db, anchor, payload, old_sig, new_sig, **args), [])
        self.assertEqual(db.execute("SELECT active,signer_pin,epoch FROM owner_state").fetchone(),
                         ("0" * 64, pin, 1))
        self.assertEqual(anchor.execute("SELECT signer_pin,event FROM owner_anchor_checkpoint "
                                        "ORDER BY seq DESC LIMIT 1").fetchone(), (pin, "signer-rotated"))
        self.assertEqual(self.anchored_status(db, anchor, scope), "OWNER_TRUST_ROOT_UNVERIFIED")
        fields = {k: scope[k] for k in ("group", "policy_version", "policy_digest", "scope_digest", "evidence_digest")}
        self.assertEqual(review.owner_anchored_scope_receipt_status(db, anchor, signer_pin=pin, **fields),
                         "OWNER_SCOPE_REVIEW_REQUIRED")
        self.assertEqual(self.consume(db, pending, self.scope_sign(pending, "stale-old"),
                                      anchor_db=anchor, signer_pin=pin, allowed_signers=trust),
                         ["OWNER_CHALLENGE_STALE"])
        self.assertEqual(review.rotate_owner_shadow_signer(db, anchor, payload, old_sig, new_sig, **args),
                         ["OWNER_TRUST_ROOT_UNVERIFIED"])
        self.assertEqual(review.issue_owner_shadow_challenge(db, dict(scope, nonce=payload["nonce"]),
                         signer_pin=pin, now=150, anchor_db=anchor), ["OWNER_NONCE_REPLAY"])
        backwards = self.rotation_fixture(db, anchor, old_pin=pin, new_pin=self.pin, nonce="7" * 64)
        self.assertEqual(review.rotate_owner_shadow_signer(
            db, anchor, backwards, self.rotation_sign(key, backwards, "back-old"),
            self.rotation_sign(self.key, backwards, "back-new"), expected=backwards,
            old_signers=trust, new_signers=self.trust, signer_pin=pin, next_signer_pin=self.pin, now=150),
            ["OWNER_ROTATION_RETIRED_SIGNER"])
        self.assertEqual(db.execute("SELECT count(*) FROM owner_scope_review").fetchone(), (1,))
        fresh = dict(scope, nonce="6" * 64)
        self.assertEqual(review.issue_owner_shadow_challenge(db, fresh, signer_pin=pin, now=150, anchor_db=anchor), [])
        message = self.root / "new-scope"
        message.write_bytes(review.owner_bootstrap_message(fresh))
        subprocess.run(["ssh-keygen", "-Y", "sign", "-f", str(key), "-n", review.OWNER_SCOPE_NAMESPACE,
                        str(message)], check=True, capture_output=True)
        self.assertEqual(self.consume(db, fresh, message.with_suffix(".sig").read_bytes(),
                                      signer_pin=pin, allowed_signers=trust, anchor_db=anchor), [])
        self.assertEqual(review.owner_anchored_scope_receipt_status(db, anchor, signer_pin=pin, **fields),
                         "OWNER_SCOPE_REVIEW_RECORDED")

    def test_owner_rotation_rejects_missing_proof_stale_snapshot_and_revoked_store(self):
        _, db = self.ledger()
        _, anchor = self.anchor(db)
        key, trust, pin = self.rotation_key()
        payload = self.rotation_fixture(db, anchor, new_pin=pin)
        old_sig = self.rotation_sign(self.key, payload, "negative-old")
        new_sig = self.rotation_sign(key, payload, "negative-new")
        args = dict(expected=payload, old_signers=self.trust, new_signers=trust,
                    signer_pin=self.pin, next_signer_pin=pin, now=150)
        def rotate(old=old_sig, new=new_sig, **overrides):
            return review.rotate_owner_shadow_signer(db, anchor, payload, old, new, **dict(args, **overrides))
        before = review.owner_ledger_digest(db)
        self.assertEqual(rotate(old=b"fake"), ["OWNER_SIGNATURE_INVALID"])
        self.assertEqual(rotate(new=old_sig), ["OWNER_SIGNATURE_INVALID"])
        self.assertEqual(rotate(new_signers=trust + self.trust), ["OWNER_TRUST_ROOT_UNVERIFIED"])
        self.assertEqual(rotate(expected=dict(payload, epoch=True)), ["OWNER_ROTATION_INVALID"])
        self.assertEqual(rotate(now=200), ["OWNER_ATTESTATION_EXPIRED"])
        self.assertEqual(review.owner_ledger_digest(db), before)
        self.assertEqual(self.anchored_issue(db, anchor), [])
        self.assertEqual(rotate(), ["OWNER_ROTATION_STALE"])
        payload = self.rotation_fixture(db, anchor, new_pin=pin)
        args["expected"] = payload
        self.assertEqual(review.owner_anchor_revoke_signer(anchor, signer_pin=self.pin), [])
        self.assertEqual(rotate(old=self.rotation_sign(self.key, payload, "revoked-old"),
                                new=self.rotation_sign(key, payload, "revoked-new")), ["OWNER_SIGNER_REVOKED"])

    def test_owner_rotation_second_commit_failure_never_enables_new_signer(self):
        class FailingAnchor(sqlite3.Connection):
            fail = False
            def commit(self):
                if self.fail:
                    raise sqlite3.OperationalError("rotation anchor outage")
                return super().commit()
        _, db = self.ledger()
        _, anchor = self.anchor(db, FailingAnchor)
        key, trust, pin = self.rotation_key()
        payload = self.rotation_fixture(db, anchor, new_pin=pin)
        anchor.fail = True
        self.assertEqual(review.rotate_owner_shadow_signer(
            db, anchor, payload, self.rotation_sign(self.key, payload, "outage-old"),
            self.rotation_sign(key, payload, "outage-new"), expected=payload,
            old_signers=self.trust, new_signers=trust, signer_pin=self.pin, next_signer_pin=pin, now=150),
            ["OWNER_ANCHOR_UNAVAILABLE"])
        anchor.fail = False
        self.assertEqual(anchor.execute("SELECT signer_pin FROM owner_anchor_checkpoint ORDER BY seq DESC LIMIT 1").fetchone(),
                         (self.pin,))
        self.assertEqual(db.execute("SELECT signer_pin FROM owner_state").fetchone(), (pin,))
        self.assertTrue(self.anchored_issue(db, anchor))
        self.assertEqual(review.issue_owner_shadow_challenge(db, self.payload, signer_pin=pin, now=150,
                         anchor_db=anchor), ["OWNER_TRUST_ROOT_UNVERIFIED"])
        self.assertEqual(review.owner_anchor_revoke_signer(anchor, signer_pin=self.pin), [])

    def recovery_checkpoint(self, anchor):
        return dict(zip(("seq", "ledger_digest", "signer_pin", "disabled"),
                        anchor.execute("SELECT seq,ledger_digest,signer_pin,disabled "
                                       "FROM owner_anchor_checkpoint ORDER BY seq DESC LIMIT 1").fetchone()))

    def test_recovery_inspection_matching_backup_never_restores_or_replays(self):
        class FailingAnchor(sqlite3.Connection):
            fail = False
            def commit(self):
                if self.fail:
                    raise sqlite3.OperationalError("fixture outage")
                return super().commit()
        path, db = self.ledger()
        anchor_path, anchor = self.anchor(db, FailingAnchor)
        self.assertEqual(self.anchored_issue(db, anchor), [])
        checkpoint = self.recovery_checkpoint(anchor)
        backup_path = self.root / "backup.sqlite"
        with sqlite3.connect(backup_path) as backup:
            db.backup(backup)
        anchor.fail = True
        self.assertEqual(self.consume(db, anchor_db=anchor), ["OWNER_ANCHOR_UNAVAILABLE"])
        anchor.fail = False
        before = (path.read_bytes(), anchor_path.read_bytes(), backup_path.read_bytes())
        report = review.owner_recovery_inspection(
            ledger_path=path, anchor_path=anchor_path, backup_path=backup_path,
            expected_checkpoint=checkpoint)
        self.assertEqual(report["status"], "OWNER_RECOVERY_LEDGER_MISMATCH")
        self.assertTrue(report["anchor_matches"])
        self.assertFalse(report["ledger_matches"])
        self.assertTrue(report["backup_matches"])
        self.assertEqual(report["backup_status"], "MATCH_REVIEW_REQUIRED")
        self.assertFalse(report["recovery_authorized"])
        self.assertFalse(report["release_authorized"])
        self.assertEqual((path.read_bytes(), anchor_path.read_bytes(), backup_path.read_bytes()), before)
        self.assertEqual(self.consume(db, anchor_db=anchor), ["OWNER_LEDGER_ROLLBACK_OR_TAMPER"])

    def test_recovery_inspection_rejects_stale_anchor_revocation_alias_and_missing_store(self):
        path, db = self.ledger()
        anchor_path, anchor = self.anchor(db)
        genesis = self.recovery_checkpoint(anchor)
        def inspect(expected, **kwargs):
            return review.owner_recovery_inspection(
                **dict(ledger_path=path, anchor_path=anchor_path,
                       expected_checkpoint=expected, **kwargs))
        self.assertEqual(inspect(genesis)["status"], "OWNER_RECOVERY_CONSISTENT_SNAPSHOT")
        self.assertEqual(inspect(dict(genesis, seq=True))["status"], "OWNER_RECOVERY_CHECKPOINT_REQUIRED")
        alias = inspect(genesis, backup_path=path)
        self.assertFalse(alias["backup_matches"])
        self.assertEqual(alias["backup_status"], "STORE_ALIAS")
        self.assertEqual(inspect(genesis, backup_path=anchor_path)["backup_status"], "STORE_ALIAS")
        missing = self.root / "missing.sqlite"
        self.assertEqual(inspect(genesis, backup_path=missing)["backup_status"], "UNAVAILABLE")
        self.assertFalse(missing.exists())
        self.assertEqual(self.anchored_issue(db, anchor), [])
        self.assertEqual(inspect(genesis)["status"], "OWNER_RECOVERY_ANCHOR_MISMATCH")
        latest = self.recovery_checkpoint(anchor)
        # A real older anchor snapshot must not be trusted just because it
        # contains syntactically valid rows.
        self.assertEqual(inspect(dict(latest, seq=latest["seq"]+1))["status"],
                         "OWNER_RECOVERY_ANCHOR_MISMATCH")
        self.assertEqual(review.owner_anchor_revoke_signer(anchor, signer_pin=self.pin), [])
        disabled = self.recovery_checkpoint(anchor)
        self.assertEqual(inspect(latest)["status"], "OWNER_RECOVERY_ANCHOR_MISMATCH")
        report = inspect(disabled)
        self.assertEqual(report["status"], "OWNER_SIGNER_REVOKED")
        self.assertFalse(report["recovery_authorized"])
        self.assertIsNone(report["ledger_matches"])

    def test_recovery_inspection_cli_is_read_only_and_refuses_overwrite(self):
        path, db = self.ledger()
        anchor_path, anchor = self.anchor(db)
        checkpoint = self.root / "trusted.json"
        checkpoint.write_text(json.dumps(self.recovery_checkpoint(anchor)))
        output = self.root / "inspection.json"
        cmd = [sys.executable, str(Path(review.__file__).resolve()), "--inspect-owner-recovery",
               "--ledger-snapshot", str(path), "--anchor-snapshot", str(anchor_path),
               "--trusted-checkpoint", str(checkpoint), "--output", str(output)]
        before = (path.read_bytes(), anchor_path.read_bytes())
        run = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        report = json.loads(output.read_text())
        self.assertEqual(report["status"], "OWNER_RECOVERY_CONSISTENT_SNAPSHOT")
        self.assertFalse(report["release_authorized"])
        previous = output.read_bytes()
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
        self.assertEqual(output.read_bytes(), previous)
        self.assertEqual((path.read_bytes(), anchor_path.read_bytes()), before)

    def test_external_anchor_injected_second_commit_failure_blocks_future_operations(self):
        class FailingAnchor(sqlite3.Connection):
            fail = False
            def commit(self):
                if self.fail:
                    raise sqlite3.OperationalError("simulated independent store outage")
                return super().commit()
        _, db = self.ledger()
        _, anchor = self.anchor(db, FailingAnchor)
        self.assertEqual(self.anchored_issue(db, anchor), [])
        before = review.owner_ledger_digest(db)
        # Primary ledger may commit before independent anchor becomes durable.
        # The operation must never report success or silently reseed the anchor.
        anchor.fail = True
        self.assertEqual(self.consume(db, anchor_db=anchor), ["OWNER_ANCHOR_UNAVAILABLE"])
        anchor.fail = False
        self.assertNotEqual(review.owner_ledger_digest(db), before)
        self.assertEqual(anchor.execute("SELECT count(*) FROM owner_anchor_checkpoint").fetchone(), (2,))
        self.assertEqual(self.consume(db, anchor_db=anchor), ["OWNER_LEDGER_ROLLBACK_OR_TAMPER"])
        self.assertEqual(self.anchored_issue(db, anchor, dict(self.payload, nonce="2" * 64)),
                         ["OWNER_LEDGER_ROLLBACK_OR_TAMPER"])

    def test_external_anchor_serializes_competing_consumers_and_failed_signatures(self):
        path, db = self.ledger()
        anchor_path, anchor = self.anchor(db)
        self.assertEqual(self.anchored_issue(db, anchor), [])
        old = anchor.execute("SELECT count(*) FROM owner_anchor_checkpoint").fetchone()
        self.assertEqual(self.consume(db, signature=b"fake", anchor_db=anchor),
                         ["OWNER_SIGNATURE_INVALID"])
        self.assertEqual(anchor.execute("SELECT count(*) FROM owner_anchor_checkpoint").fetchone(), old)
        barrier = threading.Barrier(2)
        def worker():
            with sqlite3.connect(path, timeout=15) as ledger, sqlite3.connect(anchor_path, timeout=15) as guard:
                barrier.wait(timeout=10)
                return self.consume(ledger, anchor_db=guard)
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(lambda _: worker(), range(2)))
        self.assertCountEqual(outcomes, [[], ["OWNER_NONCE_REPLAY"]])
        self.assertEqual(anchor.execute("SELECT count(*) FROM owner_anchor_checkpoint").fetchone(), (3,))
        self.assertEqual(anchor.execute("SELECT ledger_digest FROM owner_anchor_checkpoint ORDER BY seq DESC LIMIT 1").fetchone()[0],
                         review.owner_ledger_digest(db))


class OwnerOperationalPlanTest(unittest.TestCase):
    """Reuse existing synthetic graph fixtures; only exercise new decision routes."""
    setUp = GovernanceTest.setUp
    audit = GovernanceTest.audit

    def routes(self, report):
        return {r["group"]: r["route"] for r in report["operational_shadow"]["requirements"]}

    def test_owner_shadow_low_risk_versus_safety_and_unknown(self):
        self.after[STYLE] = self.before[STYLE].replace("12px", "13px")
        self.groups[1]["tests"] = ["ui.ts"]
        r = self.audit()
        self.assertEqual(self.routes(r), {
            "care": "REUSE_SCOPE_REVIEW_CANDIDATE",
            "ui": "AUTO_VALIDATE_DECORATIVE_CANDIDATE"})
        self.assertTrue(r["legacy_errors"])
        self.assertFalse(r["operational_shadow"]["operational_authorized"])
        self.assertTrue(all(not x["review_accepted"] and x["evidence_digest"] is None
                            for x in r["operational_shadow"]["requirements"]))
        self.assertEqual(set(self.routes(self.audit(fresh=False)).values()), {"BLOCKED_GRAPH_INDEX"})
        self.after["frontend/consumer.js"] = "dynamic()"
        self.assertEqual(set(self.routes(self.audit()).values()), {"BLOCKED_IMPACT_REVIEW"})
        self.after = dict(self.before, **{"safe.py": "def eligible():\n    return False\n"})
        self.assertEqual(set(self.routes(self.audit()).values()), {"OWNER_SCOPE_REVIEW_REQUIRED"})

    def test_owner_shadow_never_suppresses_hard_errors_or_protected_reviews(self):
        self.after[STYLE] = self.before[STYLE].replace("12px", "13px")
        self.groups[1]["tests"] = ["ui.ts"]
        old, new = tree(self.before), tree(self.after)
        legacy = sync.evaluate("head", "base", self.policy, self.receipts, new, old, old)
        shadow = self.audit()
        for extra in [{"protected_review": [{"path": "safe.py", "reviewed": False}]},
                      {"graph_impact": {"truncated": True}},
                      {"errors": legacy["errors"] + ["immutable path changed: old.md"]}]:
            plan = dg.operational_review_plan(dict(legacy, **extra), shadow)
            self.assertEqual({x["route"] for x in plan["requirements"]},
                             {"BLOCKED_REQUIRED_EVIDENCE"})
            self.assertFalse(plan["release_authorized"])
        self.after["CODEOWNERS"] = "new owners"
        self.assertTrue(self.audit()["operational_shadow"]["policy_migration_required"])


class OwnerReviewPacketTest(unittest.TestCase):
    """Unsigned candidate artifacts must never become an approval."""

    def setUp(self):
        self.base, self.head = "a" * 40, "b" * 40
        legacy = {
            "id": "care", "document": "CARE_WORKFLOW_GUIDE.md", "document_blob": "c" * 40,
            "source_fingerprint": "d" * 64, "state": "STALE",
            "authorities": ["backend/main.py"], "dependencies": ["backend/main.py"],
        }
        scoped = {
            "group": "care", "document": legacy["document"], "class": "safety",
            "scope_digest": "e" * 64, "legacy_state": "STALE",
            "impact": "IMPACTED", "reason_codes": ["REVIEW_STALE"],
            "changed_sources": ["backend/main.py"],
            "affected_contracts": {"CARE.ELIGIBILITY": ["CARE.ELIGIBILITY"]},
            "graph_leads": [],
        }
        route = {
            "group": "care", "scope_digest": scoped["scope_digest"],
            "source_fingerprint": legacy["source_fingerprint"],
            "document_blob": legacy["document_blob"], "legacy_state": "STALE",
            "route": "OWNER_SCOPE_REVIEW_REQUIRED", "required_tests": ["tests/test_weekly_schedule.py"],
            "evidence_digest": None, "review_accepted": False,
        }
        self.report = {
            "base": self.base, "revision": self.head, "groups": [legacy],
            "pending": [{**legacy, "changed_sources": ["backend/main.py", "old.py"]}],
            "errors": ["critical document requires review: care", "fixture hard error"],
            "graphify": {"status": "fresh", "target_sha": self.head,
                         "source_sha": self.head, "source_fingerprint": "1" * 64},
            "active_state": {"Active branch": review.BRANCH, "Active PR": str(review.PR),
                             "N2 gate": "IN_PROGRESS", "N3 state": "IN_PROGRESS"},
            "coverage_fingerprint": "2" * 64, "coverage_reviewed": False,
            "unmapped_changed_source": [], "graph_impact": {"truncated": True},
            "protected_review": [{"path": "backend/weekly_schema.py", "reviewed": False}],
            "unreviewed_deletions": [],
            "governance": {
                "base": self.base, "head": self.head, "mode": "shadow", "graph_verified": True,
                "policy_version": "p17-dg/v1", "policy_digest": "3" * 64,
                "groups": [scoped], "governance_changes": ["scripts/document_review.py"],
                "unresolved_sources": [], "release_authorized": False,
                "operational_shadow": {
                    "mode": "shadow-only", "policy_digest": "3" * 64, "requirements": [route],
                    "coverage_review_required": True, "independent_research_unchanged": True,
                    "operational_authorized": False, "release_authorized": False,
                },
            },
        }

    def packet(self, report=None, **overrides):
        args = {"expected_base": self.base, "expected_head": self.head}
        args.update(overrides)
        return review.owner_review_packet(self.report if report is None else report, **args)

    def test_unsigned_packet_keeps_actual_blockers_and_evidence_binding(self):
        before = copy.deepcopy(self.report)
        packet = self.packet()
        self.assertEqual(self.report, before)
        self.assertEqual(packet, self.packet())
        self.assertFalse(packet["review_accepted"])
        self.assertFalse(packet["release_authorized"])
        self.assertFalse(packet["operational_authorized"])
        self.assertEqual(packet["provenance"], "CANDIDATE_AUDIT_UNTRUSTED")
        self.assertEqual(packet["ordinary_errors"], sorted(self.report["errors"]))
        self.assertIn("final acceptance requires protected change review", packet["strict_errors"])
        self.assertIn("final acceptance requires N3 verification", packet["strict_errors"])
        self.assertTrue(packet["coverage_review_required"])
        self.assertEqual(packet["groups"][0]["baseline_changed_sources"], ["backend/main.py", "old.py"])
        self.assertEqual(packet["groups"][0]["pr_changed_sources"], ["backend/main.py"])
        self.assertEqual(packet["packet_digest"], review.fingerprint(
            {k: v for k, v in packet.items() if k != "packet_digest"}))
        self.report["errors"].append("another blocker")
        self.assertNotEqual(self.packet()["packet_digest"], packet["packet_digest"])

    def test_unsigned_packet_rejects_mismatched_head_graph_and_scope(self):
        with self.assertRaisesRegex(ValueError, "CANDIDATE_MISMATCH"):
            self.packet(expected_head="4" * 40)
        for mutate, error in [
            (lambda r: r["graphify"].update(status="stale"), "GRAPH_UNVERIFIED"),
            (lambda r: r["governance"].update(graph_verified=False), "GRAPH_UNVERIFIED"),
            (lambda r: r["governance"].update(release_authorized=True), "UNEXPECTED_AUTHORITY"),
            (lambda r: r["governance"]["operational_shadow"].update(policy_digest="9" * 64),
             "UNEXPECTED_AUTHORITY"),
            (lambda r: r["governance"]["groups"].append(r["governance"]["groups"][0]),
             "DUPLICATE_OR_INVALID_GROUP"),
            (lambda r: r["governance"]["operational_shadow"].update(requirements=[]), "GROUP_MISMATCH"),
            (lambda r: r["governance"]["groups"][0].update(scope_digest="9" * 64), "SCOPE_MISMATCH"),
            (lambda r: r["pending"][0].update(document_blob="8" * 40), "PENDING_MISMATCH"),
        ]:
            with self.subTest(error=error):
                changed = copy.deepcopy(self.report)
                mutate(changed)
                with self.assertRaisesRegex(ValueError, error):
                    self.packet(changed)

    def test_packet_cli_is_read_only_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as folder:
            registry = Path(folder) / "registry.json"
            output = Path(folder) / "packet.json"
            registry.write_text(json.dumps(self.report))
            original = registry.read_bytes()
            cmd = [sys.executable, str(ROOT / "scripts/document_review.py"),
                   "--registry", str(registry), "--output", str(output),
                   "--prepare-owner-packet", "--expected-base", self.base,
                   "--expected-head", self.head]
            run = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
            self.assertEqual(json.loads(output.read_text()), self.packet())
            saved = output.read_bytes()
            rerun = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(rerun.returncode, 2)
            self.assertEqual(output.read_bytes(), saved)
            self.assertEqual(registry.read_bytes(), original)

    def test_independent_recompute_uses_exact_git_objects_and_rejects_modified_packet(self):
        packet = self.packet()
        with patch.object(sync, "audit", return_value=self.report) as audit:
            result = review.recompute_owner_review_packet(
                expected_base=self.base, expected_head=self.head, index=Path("separate-index"),
                candidate_packet=packet)
            self.assertEqual(result, packet)
            audit.assert_called_once_with(self.head, self.base, index=Path("separate-index"),
                                          expected_branch=review.BRANCH, expected_pr=review.PR)
            changed = copy.deepcopy(packet)
            changed["ordinary_errors"] = []
            # Even a candidate-supplied recomputed hash is not trusted.
            changed["packet_digest"] = review.fingerprint(
                {k: v for k, v in changed.items() if k != "packet_digest"})
            with self.assertRaisesRegex(ValueError, "RECOMPUTATION_MISMATCH"):
                review.recompute_owner_review_packet(
                    expected_base=self.base, expected_head=self.head, index=Path("separate-index"),
                    candidate_packet=changed)
        changed = copy.deepcopy(self.report)
        changed["graphify"]["source_sha"] = "f" * 40
        with patch.object(sync, "audit", return_value=changed):
            with self.assertRaisesRegex(ValueError, "GRAPH_UNVERIFIED"):
                review.recompute_owner_review_packet(
                    expected_base=self.base, expected_head=self.head, index=Path("separate-index"))

