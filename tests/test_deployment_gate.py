"""Production release contract; every provider request is mocked."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("gate", ROOT/"scripts/deployment_gate.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class GitFixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cwd = os.getcwd()
        os.chdir(self.tmp.name)
        self.addCleanup(os.chdir, self.cwd)
        self.git("init", "-q")
        self.git("config", "user.name", "Gate Test")
        self.git("config", "user.email", "gate@example.invalid")
        for name in gate.CONFIGS:
            self.write(name, json.dumps({"rewrites": [{"source": "/api", "destination": "https://example.invalid"}]}))
        for name in ("frontend/src/App.tsx", "frontend/package-lock.json", "frontend/tests/ui.test.ts",
                     "backend/main.py", "tests/check.py", "README.md", "graphify-out/INDEX.md"):
            self.write(name, "original")
        self.base = self.commit()
        for name in gate.CONFIGS:
            config = json.loads(Path(name).read_text())
            config["git"] = {"deploymentEnabled": False}
            self.write(name, json.dumps(config))
        self.disabled = self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", *args], text=True).strip()

    def write(self, path, value):
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(value, encoding="utf-8")

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def test_bootstrap_policy_only_and_evidence_equivalence(self):
        result = gate.plan(self.base, self.disabled)
        self.assertFalse(result["runtime_changed"])
        self.assertTrue(result["gate_changed"])
        self.assertEqual(gate.digest(gate.manifest(self.base, gate.evidence_path)),
                         result["evidence_fingerprint"])

    def test_docs_graph_test_backend_ci_only_do_not_deploy(self):
        for path in ("README.md", "stages/N3_UX.md", "graphify-out/INDEX.md",
                     "tests/check.py", "frontend/tests/ui.test.ts", "backend/main.py",
                     ".github/workflows/x.yml", "scripts/x.py"):
            with self.subTest(path=path):
                self.write(path, "changed")
                head = self.commit()
                self.assertFalse(gate.plan(self.disabled, head)["runtime_changed"])

    def test_frontend_source_lock_asset_config_rewrite_and_delete_deploy(self):
        for path in ("frontend/src/App.tsx", "frontend/package-lock.json",
                     "frontend/public/icon.svg", "frontend/vite.config.ts", "new-shared.js"):
            with self.subTest(path=path):
                self.write(path, "changed")
                head = self.commit()
                self.assertIn(path, gate.plan(self.disabled, head)["runtime_paths"])
        config = json.loads(Path("vercel.json").read_text())
        config["rewrites"][0]["destination"] = "https://other.invalid"
        self.write("vercel.json", json.dumps(config))
        self.assertIn("vercel.json", gate.plan(self.disabled, self.commit())["runtime_paths"])
        Path("frontend/src/App.tsx").unlink()
        self.assertIn("frontend/src/App.tsx", gate.plan(self.disabled, self.commit())["runtime_paths"])

    def test_native_main_only_policy_keeps_legacy_release_disabled(self):
        for path in gate.CONFIGS:
            config = json.loads(Path(path).read_text())
            config["git"]["deploymentEnabled"] = {"**": False, "main": True}
            self.write(path, json.dumps(config))
        native = self.commit()
        result = gate.plan(self.disabled, native)
        self.assertFalse(result["runtime_changed"])
        self.assertTrue(result["gate_changed"])
        with self.assertRaisesRegex(gate.GateError, "must be disabled"):
            gate.verify_disabled(native)
        for path in gate.CONFIGS:
            config = json.loads(Path(path).read_text())
            config["git"]["deploymentEnabled"] = {"*": False, "main": True}
            self.write(path, json.dumps(config))
        with self.assertRaises(gate.GateError):
            gate.plan(native, self.commit())

    def test_checked_in_native_configs(self):
        for path in gate.CONFIGS:
            config = json.loads((ROOT / path).read_text(encoding="utf-8"))
            self.assertEqual(config["git"]["deploymentEnabled"], {"**": False, "main": True})

    def test_missing_auto_disable_fails_closed(self):
        self.write("frontend/vercel.json", "{}")
        with self.assertRaises(gate.GateError):
            gate.plan(self.disabled, self.commit())

    def test_test_changes_invalidate_release_evidence(self):
        self.write("tests/check.py", "different assertion")
        head = self.commit()
        with self.assertRaisesRegex(gate.GateError, "No matching ancestor"):
            gate.find_evidence(head, self.disabled, Mock())

    def test_matching_ancestor_with_all_ten_runs(self):
        self.write("README.md", "new docs")
        head = self.commit()
        result = gate.find_evidence(head, self.disabled, lambda sha: runs(sha))
        self.assertEqual(result["sha"], self.disabled)
        self.assertEqual(len(result["runs"]), 10)

    def test_latest_failed_or_missing_workflow_rejected(self):
        bad = runs(self.disabled)
        bad.append({**bad[0], "id": 100, "conclusion": "failure"})
        with self.assertRaisesRegex(gate.GateError, "Missing/failed"):
            gate.find_evidence(self.disabled, self.disabled, lambda _: bad)
        with self.assertRaisesRegex(gate.GateError, "Missing/failed"):
            gate.find_evidence(self.disabled, self.disabled, lambda _: bad[1:-1])

    def test_fork_or_unrelated_commit_not_evidence(self):
        bad = runs(self.disabled)
        bad[0]["head_repository"] = {"full_name": "fork/shelter"}
        with self.assertRaisesRegex(gate.GateError, "Missing/failed"):
            gate.find_evidence(self.disabled, self.disabled, lambda _: bad)
        self.git("checkout", "--detach", self.base)
        self.write("README.md", "unrelated branch")
        unrelated = self.commit()
        with self.assertRaises(gate.GateError):
            gate.find_evidence(self.disabled, unrelated, Mock())


def runs(sha):
    return [{"head_sha": sha, "event": "pull_request",
             "head_repository": {"full_name": gate.REPO}, "path": path, "id": i+1,
             "status": "completed", "conclusion": "success"}
            for i, path in enumerate(sorted(gate.REQUIRED))]


class ProviderContract(unittest.TestCase):
    now = 1_800_000_000
    fp = "a"*64
    other = "b"*64

    def row(self, state="READY", fingerprint=None, age=100, assigned=True):
        return {"readyState": state, "createdAt": (self.now-age)*1000,
                "aliasAssigned": assigned, "meta": {"shelterInputFingerprint": fingerprint or self.fp}}

    def test_duplicate_current_release_skips(self):
        self.assertEqual(gate.decide_deployment([self.row()], self.fp, self.now), "already_deployed")

    def test_new_release_and_older_ready_unassigned(self):
        rows = [self.row(fingerprint=self.other), self.row(fingerprint="c"*64, age=200, assigned=False)]
        self.assertEqual(gate.decide_deployment(rows, self.fp, self.now), "deploy")

    def test_active_or_unassigned_latest_matching_blocks(self):
        for row in (self.row("BUILDING"), self.row(assigned=False), self.row("UNKNOWN")):
            with self.subTest(state=row["readyState"]), self.assertRaises(gate.GateError):
                gate.decide_deployment([row], self.fp, self.now)

    def test_failed_retry_requires_manual_and_cooldown(self):
        failed = self.row("ERROR", age=90000)
        with self.assertRaisesRegex(gate.GateError, "manual retry"):
            gate.decide_deployment([failed], self.fp, self.now)
        self.assertEqual(gate.decide_deployment([failed], self.fp, self.now, retry_failed=True), "retry")
        with self.assertRaisesRegex(gate.GateError, "24 hours"):
            gate.decide_deployment([self.row("ERROR")], self.fp, self.now, retry_failed=True)

    def test_daily_attempt_cap(self):
        rows = [self.row("ERROR", self.other, age=i+1) for i in range(5)]
        with self.assertRaisesRegex(gate.GateError, "cap reached"):
            gate.decide_deployment(rows, self.fp, self.now)

    def test_old_success_not_current_requires_rollback(self):
        with self.assertRaisesRegex(gate.GateError, "rollback"):
            gate.decide_deployment([self.row(fingerprint=self.other), self.row(age=200)], self.fp, self.now)

    def test_provider_bound_to_project_and_sha(self):
        v = gate.Vercel("fake-token", "prj_example", "team_example")
        v.call = Mock(return_value={"id": "prj_example", "name": gate.PROJECT,
                                   "rootDirectory": "frontend",
                                   "link": {"type": "github", "repoId": 123, "productionBranch": "main"}})
        v.validate_project("123")
        with self.assertRaises(gate.GateError):
            v.validate_project("456")
        v.call.reset_mock()
        v.create("c"*40, self.fp, "d"*40, "123")
        args = v.call.call_args.args
        self.assertEqual(args[0], "v13/deployments")
        self.assertIsNone(args[1])
        self.assertEqual(args[2]["gitSource"], {"type": "github", "repoId": 123, "ref": "main", "sha": "c"*40})
        self.assertEqual(args[2]["target"], "production")
        self.assertEqual(args[2]["meta"]["shelterInputFingerprint"], self.fp)

    def test_no_provider_call_on_non_main_stale_or_fork(self):
        env = {"GITHUB_REPOSITORY": gate.REPO, "GITHUB_REF": "refs/heads/main",
               "GITHUB_SHA": "a"*40, "GITHUB_EVENT_NAME": "push"}
        with patch.dict(os.environ, env, clear=True), patch.object(gate, "github_get",
                return_value={"commit": {"sha": "b"*40}}) as get:
            with self.assertRaisesRegex(gate.GateError, "stale"):
                gate.main_current("a"*40)
            get.reset_mock()
            os.environ["GITHUB_REF"] = "refs/heads/improve/example"
            with self.assertRaises(gate.GateError):
                gate.main_current("a"*40)
            get.assert_not_called()

    def test_missing_credentials_blocks(self):
        with self.assertRaises(gate.GateError):
            gate.Vercel("", "", "")

    def test_http_429_is_not_retried(self):
        from urllib.error import HTTPError
        opener = Mock()
        opener.open.side_effect = HTTPError("https://api.vercel.com", 429, "rate limited", {}, None)
        with patch.object(gate, "build_opener", return_value=opener), self.assertRaisesRegex(gate.GateError, "429"):
            gate.request_json("https://api.vercel.com/v13/deployments", "fake-token", {"test": True})
        opener.open.assert_called_once()


if __name__ == "__main__":
    unittest.main()
