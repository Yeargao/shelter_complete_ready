"""GitHub Actions production gate for Shelter's Vercel frontend.

Native Git integration is active; workflow plan, tests and CI evidence are read-only.
The legacy API release command remains fail-closed while Git deployment is enabled.
A release is NOT a certification of the research/WCAG/document final gates.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, quote
from urllib.request import Request, build_opener, HTTPRedirectHandler

REPO = "Yeargao/shelter_complete_ready"
PROJECT = "shelter-complete-ready"
CONFIGS = {"vercel.json", "frontend/vercel.json"}
GATE_FILES = CONFIGS | {
    "scripts/deployment_gate.py", "tests/test_deployment_gate.py",
    ".github/workflows/deployment-gate.yml",
}
GATE_ONLY = GATE_FILES - CONFIGS
REQUIRED = {
    ".github/workflows/" + name + ".yml" for name in (
        "chat-agent-regression", "reversible-care-regression",
        "chatbot-hybrid-scenarios", "chatbot-semantic-pilot",
        "chatbot-natural-language-candidate", "chatbot-isolated-browser",
        "chatbot-research-validation", "n3-ux",
        "document-consistency", "graphify-index",
    )
}
SHA = re.compile(r"[0-9a-f]{40}")
DAY = 86400
ACTIVE = {"QUEUED", "BUILDING", "INITIALIZING", "DEPLOYING"}
FAILED = {"ERROR", "CANCELED", "CANCELLED", "BLOCKED"}


class GateError(RuntimeError):
    pass


def git(*args):
    return subprocess.check_output(["git", *args])


def revision(value):
    if not SHA.fullmatch(value):
        raise GateError("Expected full Git commit SHA")
    return git("rev-parse", value + "^{commit}").decode().strip()


def tree(ref):
    rows = {}
    for record in git("ls-tree", "-rz", "--full-tree", revision(ref)).split(b"\0"):
        if not record:
            continue
        info, path = record.split(b"\t", 1)
        mode, kind, oid = info.decode().split()
        rows[path.decode("utf-8")] = (mode, kind, oid)
    return rows


def document_path(path):
    return (path.startswith("graphify-out/") or
            ("/" not in path and path.endswith(".md")) or
            (path.startswith("stages/") and path.endswith(".md")) or
            path in {"stages/DOCUMENT_SYNC.json", "stages/DOCUMENT_REVIEWS.json"})


def runtime_path(path):
    """Vite and the committed Vercel configs are the only known web build inputs.

    Unknown root/shared files are conservatively included. Backend is hosted
    separately on Render. Test directories are not in the Vite/tsc build.
    """
    if path in CONFIGS:
        return True
    if document_path(path) or path in {".gitignore", ".gitattributes", ".env.example"}:
        return False
    if path.startswith(("backend/", "models/", "stage2_training/", "research/",
                        "tests/", "scripts/", ".github/", "frontend/tests/")):
        return False
    return True


def evidence_path(path):
    # Release machinery has its own fresh contract tests. Git deployment policy
    # alone is excluded from normalized configs, NOT rewrites/build settings.
    return not document_path(path) and path not in GATE_ONLY


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False).encode()).hexdigest()


def config_payload(ref, path):
    value = json.loads(git("show", revision(ref) + ":" + path))
    if not isinstance(value, dict):
        raise GateError("Invalid Vercel config: " + path)
    return value


def normalized_config(ref, path):
    value = config_payload(ref, path)
    git_settings = value.get("git")
    if isinstance(git_settings, dict):
        git_settings.pop("deploymentEnabled", None)
        if not git_settings:
            value.pop("git")
    return digest(value)


def manifest(ref, predicate):
    rows = tree(ref)
    result = {}
    for path, (mode, kind, oid) in rows.items():
        if not predicate(path):
            continue
        if path in CONFIGS:
            if kind != "blob" or mode != "100644":
                raise GateError("Vercel config must be a regular file")
            oid = normalized_config(ref, path)
        result[path] = [mode, kind, oid]
    return result


def verify_disabled(ref):
    for path in sorted(CONFIGS):
        if config_payload(ref, path).get("git", {}).get("deploymentEnabled") is not False:
            raise GateError("Git auto deployment must be disabled: " + path)


def verify_plan_policy(ref):
    policies = [config_payload(ref, path).get("git", {}).get("deploymentEnabled")
                for path in sorted(CONFIGS)]
    native = {"**": False, "main": True}
    if not (all(value is False for value in policies)
            or all(isinstance(value, dict) and value == native
                   and value.get("**") is False and value.get("main") is True
                   for value in policies)):
        raise GateError("Both Vercel configs must use the same supported deployment policy")


def plan(base, head):
    base, head = revision(base), revision(head)
    verify_plan_policy(head)
    before, after = manifest(base, runtime_path), manifest(head, runtime_path)
    changed = sorted(p for p in before.keys() | after.keys() if before.get(p) != after.get(p))
    a, b = tree(base), tree(head)
    all_changed = sorted(p for p in a.keys() | b.keys() if a.get(p) != b.get(p))
    return {
        "base": base, "head": head, "runtime_changed": bool(changed),
        "runtime_paths": changed, "non_runtime_paths": sorted(set(all_changed)-set(changed)),
        "gate_changed": bool(GATE_FILES & set(all_changed)),
        "fingerprint": digest(after), "evidence_fingerprint": digest(manifest(head, evidence_path)),
    }


def ancestor(old, new):
    return subprocess.run(["git", "merge-base", "--is-ancestor", old, new],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def missing_workflows(runs, sha):
    latest = {}
    for run in runs:
        if (run.get("head_sha") != sha or run.get("event") not in
                {"pull_request", "push", "workflow_dispatch"} or
                (run.get("head_repository") or {}).get("full_name") != REPO):
            continue
        path = run.get("path")
        if path in REQUIRED and (path not in latest or run["id"] > latest[path]["id"]):
            latest[path] = run
    missing = sorted(p for p in REQUIRED if p not in latest or
                     latest[p].get("status") != "completed" or
                     latest[p].get("conclusion") != "success")
    return missing, {
        p: latest[p]["id"] for p in sorted(REQUIRED) if p in latest and p not in missing
    }


def find_evidence(head, tested_sha, get_runs):
    want = digest(manifest(head, evidence_path))
    if tested_sha:
        candidates = [revision(tested_sha)]
    else:
        # Bounded ancestry search, never use a merely similar PR or unrelated SHA.
        candidates = git("log", "--max-count=40", "--format=%H", head).decode().splitlines()
    for candidate in candidates:
        if not ancestor(candidate, head) or digest(manifest(candidate, evidence_path)) != want:
            continue
        missing, runs = missing_workflows(get_runs(candidate), candidate)
        if not missing:
            return {"sha": candidate, "runs": runs, "fingerprint": want}
        if tested_sha:
            raise GateError("Missing/failed evidence on tested SHA: " + ", ".join(missing))
    raise GateError("No matching ancestor with all ten successful workflows; supply tested_sha after CI")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def request_json(url, token, body=None):
    headers = {"Authorization": "Bearer " + token, "Accept": "application/json",
               "Content-Type": "application/json", "User-Agent": "shelter-deployment-gate"}
    request = Request(url, data=None if body is None else json.dumps(body).encode(),
                      headers=headers, method="GET" if body is None else "POST")
    try:
        with build_opener(NoRedirect()).open(request, timeout=45) as response:
            return json.load(response)
    except HTTPError as exc:
        if exc.code == 429:
            raise GateError("Provider rate limited (HTTP 429); no automatic retry") from None
        raise GateError("Provider HTTP " + str(exc.code) + "; no automatic retry") from None
    except (URLError, TimeoutError):
        raise GateError("Provider connection failed; reconcile deployment list before retry") from None


def github_get(path):
    return request_json("https://api.github.com/repos/" + REPO + "/" + path, os.environ["GH_TOKEN"])


def get_runs(sha):
    return github_get("actions/runs?" + urlencode({"head_sha": sha, "per_page": 100}))["workflow_runs"]


def main_current(head):
    if os.environ.get("GITHUB_REPOSITORY") != REPO or os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise GateError("Production only from this repository's main")
    if os.environ.get("GITHUB_SHA") != head or github_get("branches/main")["commit"]["sha"] != head:
        raise GateError("Main advanced; do not deploy stale checkout")
    if os.environ.get("GITHUB_EVENT_NAME") not in {"push", "workflow_dispatch"}:
        raise GateError("Unexpected production trigger")


def provider_state(row):
    return row.get("readyState") or row.get("state")


def created_seconds(row):
    value = row.get("createdAt") or row.get("created")
    if value is None:
        raise GateError("Missing provider deployment timestamp")
    return int(value) / 1000


def provider_fingerprint(row):
    meta = row.get("meta") or {}
    value = meta.get("shelterInputFingerprint")
    if value and re.fullmatch(r"[0-9a-f]{64}", value):
        return value
    old = meta.get("githubCommitSha") or (row.get("gitSource") or {}).get("sha")
    if isinstance(old, str) and SHA.fullmatch(old):
        try:
            return digest(manifest(old, runtime_path))
        except (subprocess.CalledProcessError, GateError, ValueError):
            return None
    return None


def decide_deployment(rows, fingerprint, now, max_daily=5, retry_failed=False):
    """Read provider history. Never retry a failed or unknown in-flight release automatically."""
    rows = sorted(rows, key=created_seconds, reverse=True)
    for row in rows:
        if provider_state(row) not in ACTIVE | FAILED | {"READY"}:
            raise GateError("Unknown deployment state; reconcile in dashboard")
        if provider_state(row) in ACTIVE:
            raise GateError("Production deployment active or not yet assigned; reconcile first")
    if rows and provider_state(rows[0]) == "READY" and not rows[0].get("aliasAssigned"):
        raise GateError("Latest production deployment is ready but not assigned; reconcile first")
    ready = next((r for r in rows if provider_state(r) == "READY" and r.get("aliasAssigned")), None)
    if ready and provider_fingerprint(ready) == fingerprint:
        return "already_deployed"
    matching = next((r for r in rows if provider_fingerprint(r) == fingerprint), None)
    if matching:
        if provider_state(matching) == "READY":
            raise GateError("Historical release matches but is no longer current; use dashboard rollback")
        if not retry_failed:
            raise GateError("Previous release failed; explicit manual retry required")
        if now-created_seconds(matching) < DAY:
            raise GateError("Previous matching failed attempt less than 24 hours ago")
    if sum(0 <= now-created_seconds(r) < DAY for r in rows) >= max_daily:
        raise GateError("Project daily production attempt cap reached; no automatic retry")
    return "retry" if matching else "deploy"


class Vercel:
    def __init__(self, token, project_id, org_id):
        if not token or not project_id.startswith("prj_") or not org_id:
            raise GateError("Configure VERCEL_TOKEN, VERCEL_PROJECT_ID, VERCEL_ORG_ID")
        self.token, self.project_id = token, project_id
        self.scope = {"teamId": org_id} if org_id.startswith("team_") else {}

    def call(self, path, query=None, body=None):
        qs = urlencode({**self.scope, **(query or {})})
        return request_json("https://api.vercel.com/" + path + ("?" + qs if qs else ""),
                            self.token, body)

    def validate_project(self, repo_id):
        project = self.call("v9/projects/" + quote(self.project_id, safe=""))
        link = project.get("link") or {}
        if (project.get("id") != self.project_id or project.get("name") != PROJECT or
                link.get("type") != "github" or str(link.get("repoId")) != str(repo_id) or
                link.get("productionBranch") != "main" or
                project.get("rootDirectory") not in (None, "", ".", "frontend")):
            raise GateError("Vercel project, repository, root or production branch mismatch")

    def deployments(self):
        response = self.call("v7/deployments", {"projectId": self.project_id,
                              "target": "production", "limit": 100})
        rows = response["deployments"]
        if not isinstance(rows, list):
            raise GateError("Unexpected provider deployment list")
        return rows

    def create(self, head, fingerprint, evidence_sha, repo_id, retry_failed=False):
        return self.call("v13/deployments", {"forceNew": "1"} if retry_failed else None, {
            "name": PROJECT, "project": self.project_id, "target": "production",
            "gitSource": {"type": "github", "repoId": int(repo_id), "ref": "main", "sha": head},
            "meta": {"shelterInputFingerprint": fingerprint, "shelterCommitSha": head,
                     "shelterEvidenceSha": evidence_sha},
        })

    def wait_ready(self, deployment_id):
        if not re.fullmatch(r"dpl_[A-Za-z0-9]+", deployment_id):
            raise GateError("Unexpected deployment ID; reconcile manually")
        for _ in range(60):
            result = self.call("v13/deployments/" + deployment_id)
            state = provider_state(result)
            if state == "READY" and result.get("aliasAssigned") and result.get("target") == "production":
                return result
            if state in FAILED:
                raise GateError("Vercel deployment " + deployment_id + " ended " + state)
            time.sleep(15)
        raise GateError("Deployment still unverified; do not automatically retry")


def prior_rate_limit(head, fingerprint, now):
    # A rejected Git integration deployment may not have a deployment object.
    for sha in git("log", "--first-parent", "--max-count=8", "--format=%H", head).decode().splitlines():
        if digest(manifest(sha, runtime_path)) != fingerprint:
            break
        for status in github_get("commits/" + sha + "/status").get("statuses", []):
            description = (status.get("description") or "").lower()
            if status.get("context") == "Vercel" and ("rate limited" in description or "rate limit" in description):
                stamp = datetime.fromisoformat(status["updated_at"].replace("Z", "+00:00")).timestamp()
                if now-stamp < DAY:
                    raise GateError("Recent Vercel rate limit in GitHub status; wait 24 hours")


def write_report(path, report):
    Path(path).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def release(args):
    head = revision(args.head)
    verify_disabled(head)
    main_current(head)
    if os.environ.get("VERCEL_DEPLOY_ENABLED") != "true":
        raise GateError("Production gate disabled")
    if args.retry_failed and os.environ["GITHUB_EVENT_NAME"] != "workflow_dispatch":
        raise GateError("Retry is manual only")
    if not 1 <= args.max_daily <= 10:
        raise GateError("Daily attempt cap must be 1..10")
    if os.environ["GITHUB_EVENT_NAME"] == "push":
        if not args.base or not plan(args.base, head)["runtime_changed"]:
            raise GateError("No Vercel runtime change on main push")
    evidence = find_evidence(head, args.tested_sha, get_runs)
    fingerprint = digest(manifest(head, runtime_path))
    report = {"head": head, "fingerprint": fingerprint, "evidence": evidence,
              "status": "checking", "deployment_id": None}
    write_report(args.output, report)
    try:
        prior_rate_limit(head, fingerprint, time.time())
        provider = Vercel(os.environ.get("VERCEL_TOKEN", ""), os.environ.get("VERCEL_PROJECT_ID", ""),
                          os.environ.get("VERCEL_ORG_ID", ""))
        repo_id = os.environ["GITHUB_REPOSITORY_ID"]
        provider.validate_project(repo_id)
        decision = decide_deployment(provider.deployments(), fingerprint, time.time(),
                                     args.max_daily, args.retry_failed)
        report["status"] = decision
        write_report(args.output, report)
        if decision == "already_deployed":
            return
        main_current(head)  # check again immediately before the only billable call
        created = provider.create(head, fingerprint, evidence["sha"], repo_id, decision == "retry")
        report.update(status="submitted", deployment_id=created["id"])
        write_report(args.output, report)
        ready = provider.wait_ready(created["id"])
        report.update(status="ready", url=ready.get("url"))
        write_report(args.output, report)
    except GateError as exc:
        report.update(status="blocked_or_failed", reason=str(exc))
        write_report(args.output, report)
        raise


def cli():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--base", required=True)
    p.add_argument("--head", required=True)
    p.add_argument("--output", required=True)
    r = sub.add_parser("release")
    r.add_argument("--head", required=True)
    r.add_argument("--base")
    r.add_argument("--tested-sha", default="")
    r.add_argument("--retry-failed", action="store_true")
    r.add_argument("--max-daily", type=int, default=5)
    r.add_argument("--output", required=True)
    e = sub.add_parser("evidence")
    e.add_argument("--head", required=True)
    e.add_argument("--tested-sha", default="")
    e.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        if args.command == "plan":
            result = plan(args.base, args.head)
            write_report(args.output, result)
            print(json.dumps(result, ensure_ascii=False))
        elif args.command == "evidence":
            result = find_evidence(revision(args.head), args.tested_sha, get_runs)
            write_report(args.output, result)
            print(json.dumps(result, ensure_ascii=False))
        else:
            release(args)
    except (GateError, KeyError, ValueError, subprocess.CalledProcessError) as exc:
        raise SystemExit("Deployment gate stopped: " + str(exc)) from None


if __name__ == "__main__":
    cli()
