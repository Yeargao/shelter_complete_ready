"""Read-only P17 review preflight. Run enforcement from an independently protected checkout."""

import argparse
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path

from deployment_gate import REPO, REQUIRED
from graphify_retrieval import fingerprint

BRANCH = "p17/gui-local-rescheduling"
PR = 17


def api(path):
    result = subprocess.run(
        ["gh", "api", "--paginate", "repos/" + REPO + "/" + path],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise ValueError("GitHub read unavailable: " + path.split("?")[0])
    decoder = json.JSONDecoder()
    remaining = result.stdout.strip()
    pages = []
    while remaining:
        page, end = decoder.raw_decode(remaining)
        pages.append(page)
        remaining = remaining[end:].strip()
    if pages and isinstance(pages[0], list):
        return [item for page in pages for item in page]
    if len(pages) != 1:
        raise ValueError("Ambiguous GitHub response")
    return pages[0]


def binding(report):
    groups = report["governance"]["groups"]
    return fingerprint(
        {
            "base": report["base"],
            "head": report["revision"],
            "policy": report["governance"]["policy_version"],
            "scopes": {g["group"]: g["scope_digest"] for g in groups},
        }
    )


# Candidate-only detached signature primitive. The trusted caller (not the
# candidate or an AI-writable GitHub setting) must supply the independently
# pinned signer bytes, expected binding, clock and replay ledger snapshot.
# This does not issue a receipt, consume a nonce or authorize release.
OWNER_BOOTSTRAP_NAMESPACE = "p17-governance-bootstrap-v1"
OWNER_BOOTSTRAP_FIELDS = {
    "kind", "repo", "pr", "base", "head", "policy_version", "policy_digest",
    "scope_digest", "evidence_digest", "nonce", "issued_at", "expires_at",
}


def owner_bootstrap_message(payload):
    return (json.dumps(payload, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")


def owner_bootstrap_errors(payload, signature, *, expected, allowed_signers,
                           trusted_signers_sha256, now, consumed_nonces):
    """Shadow verification only; a successful result is not release authority."""
    if (
        not isinstance(payload, dict)
        or set(payload) != OWNER_BOOTSTRAP_FIELDS
        or payload != expected
        or payload.get("kind") != "owner-policy-migration"
        or payload.get("repo") != REPO
        or type(payload.get("pr")) is not int
        or payload["pr"] != PR
    ):
        return ["OWNER_BINDING_INVALID"]
    for key, width in (("base", 40), ("head", 40), ("policy_digest", 64),
                       ("scope_digest", 64), ("evidence_digest", 64), ("nonce", 64)):
        value = payload[key]
        if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{%d}" % width, value):
            return ["OWNER_BINDING_INVALID"]
    version = payload["policy_version"]
    if not isinstance(version, str) or not re.fullmatch(r"[A-Za-z0-9./_-]{1,80}", version):
        return ["OWNER_BINDING_INVALID"]
    issued, expires = payload["issued_at"], payload["expires_at"]
    if (
        type(now) is not int or type(issued) is not int or type(expires) is not int
        or not (issued <= now < expires)
        or not (0 < expires - issued <= 86400)
    ):
        return ["OWNER_ATTESTATION_EXPIRED"]
    if not isinstance(consumed_nonces, (set, frozenset)):
        return ["OWNER_REPLAY_LEDGER_UNAVAILABLE"]
    if payload["nonce"] in consumed_nonces:
        return ["OWNER_NONCE_REPLAY"]
    if (
        not isinstance(allowed_signers, bytes)
        or not allowed_signers
        or len(allowed_signers) > 16384
        or not isinstance(trusted_signers_sha256, str)
        or hashlib.sha256(allowed_signers).hexdigest() != trusted_signers_sha256
    ):
        return ["OWNER_TRUST_ROOT_UNVERIFIED"]
    if not isinstance(signature, bytes) or not signature or len(signature) > 16384:
        return ["OWNER_SIGNATURE_INVALID"]
    try:
        with tempfile.TemporaryDirectory() as directory:
            trust = Path(directory) / "allowed_signers"
            sig = Path(directory) / "attestation.sig"
            trust.write_bytes(allowed_signers)
            sig.write_bytes(signature)
            result = subprocess.run(
                ["ssh-keygen", "-Y", "verify", "-f", str(trust), "-I", "owner",
                 "-n", OWNER_BOOTSTRAP_NAMESPACE, "-s", str(sig)],
                input=owner_bootstrap_message(payload), capture_output=True,
                check=False, timeout=10,
            )
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return ["OWNER_VERIFIER_UNAVAILABLE"]
    return [] if result.returncode == 0 else ["OWNER_SIGNATURE_INVALID"]



def review_errors(reviews, permissions, authority, author, head, marker, groups):
    """Evaluate the last substantive decision per reviewer, including dismissals."""
    decisions = {}
    for row in sorted(reviews, key=lambda item: item["id"]):
        if row.get("state") not in ("COMMENTED", "PENDING"):
            decisions[row["user"]["login"].casefold()] = row
    covered = set()
    for login, row in decisions.items():
        if row["state"] == "CHANGES_REQUESTED":
            return ["REVIEW_REQUIRED: unresolved change request"]
        if (
            row["state"] != "APPROVED"
            or row["user"].get("type") != "User"
            or login == author.casefold()
            or not row.get("submitted_at")
            or permissions.get(login) not in ("admin", "maintain", "write")
            or row.get("commit_id") != head
            or marker not in (row.get("body") or "").splitlines()
        ):
            continue
        covered.update(authority.get(login, []))
    return ["REVIEW_UNTRUSTED: " + key for key in sorted(set(groups) - covered)]


def check_runs(runs, base, head):
    paths = REQUIRED | {
        ".github/workflows/deployment-gate.yml",
        ".github/workflows/amendment-contract-acceptance.yml",
    }
    latest = {}
    for run in runs:
        if (
            run.get("event") != "pull_request"
            or run.get("head_sha") != head
            or (run.get("head_repository") or {}).get("full_name") != REPO
            or not any(
                p.get("number") == PR
                and p.get("base", {}).get("sha") == base
                and p.get("head", {}).get("sha") == head
                for p in run.get("pull_requests", [])
            )
        ):
            continue
        path = run["path"]
        if path in paths and run["id"] > latest.get(path, {}).get("id", 0):
            latest[path] = run
    return sorted(
        path
        for path in paths
        if latest.get(path, {}).get("status") != "completed"
        or latest[path].get("conclusion") != "success"
    )


def collect(report):
    head, base = report["revision"], report["base"]
    pr = api("pulls/17")
    errors = []
    if (
        pr["head"]["sha"] != head
        or pr["base"]["sha"] != base
        or pr["base"]["ref"] != "main"
        or pr["head"]["repo"]["full_name"] != REPO
        or pr["head"]["ref"] != BRANCH
        or pr["state"] != "open"
        or pr["draft"]
    ):
        errors.append("REVIEW_REQUIRED: PR state or candidate mismatch")
    # Read authority exclusively from the PR's base object. A candidate cannot
    # nominate itself, even when its goal is to introduce governance changes.
    trusted = json.loads(
        subprocess.check_output(["git", "show", base + ":stages/DOCUMENT_SYNC.json"])
    )
    authority = trusted.get("governance_review_authority", {})
    if not authority:
        errors.append(
            "POLICY_MIGRATION_REQUIRED: no independent reviewer scope on base"
        )
    groups = (
        {g["id"] for g in trusted["groups"]}
        | {g["group"] for g in report["governance"]["groups"]}
        | {"governance"}
    )
    reviews = api("pulls/17/reviews?per_page=100")
    permissions = {}
    for login in authority:
        if not re.fullmatch(r"[A-Za-z0-9-]+", login):
            raise ValueError("Invalid authorized reviewer identity on base")
        permissions[login.casefold()] = api("collaborators/" + login + "/permission")[
            "permission"
        ]
    marker = "P17-DG " + binding(report)
    errors.extend(
        review_errors(
            reviews,
            permissions,
            {k.casefold(): v for k, v in authority.items()},
            pr["user"]["login"],
            head,
            marker,
            groups,
        )
    )
    try:
        protection = api("branches/main/protection")
        reviews_policy = protection.get("required_pull_request_reviews") or {}
        if not (
            reviews_policy.get("dismiss_stale_reviews")
            and reviews_policy.get("require_code_owner_reviews")
            and (protection.get("enforce_admins") or {}).get("enabled")
            and (protection.get("required_status_checks") or {}).get("strict")
        ):
            errors.append(
                "REVIEW_UNTRUSTED: verify independent required governance gate and branch rules"
            )
    except ValueError:
        errors.append("REVIEW_UNTRUSTED: branch protection unavailable")
    runs = api("actions/runs?head_sha=" + head + "&event=pull_request&per_page=100")
    if runs["total_count"] != len(runs["workflow_runs"]):
        raise ValueError("Incomplete candidate run inventory")
    missing = check_runs(runs["workflow_runs"], base, head)
    errors.extend("CHECK_REQUIRED: " + path for path in missing)
    errors.extend(report["errors"])
    from document_sync import final_errors

    errors.extend(final_errors(report))
    if not report["governance"]["graph_verified"]:
        errors.append("GRAPH_INDEX_STALE")
    refreshed = api("pulls/17")
    if (refreshed["base"]["sha"], refreshed["head"]["sha"]) != (base, head):
        errors.append("REVIEW_STALE: PR changed during preflight")
    return {
        "base": base,
        "head": head,
        "scope_marker": marker,
        "github_reviews": len(reviews),
        "errors": sorted(set(errors)),
        "mode": "read-only preflight",
        "release_authorized": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        report = collect(json.loads(args.registry.read_text()))
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        subprocess.CalledProcessError,
    ) as exc:
        report = {
            "errors": ["CHECK_EXECUTION_ERROR: " + str(exc)],
            "release_authorized": False,
        }
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
    return int(bool(report["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())
