"""Read-only P17 review preflight. Run enforcement from an independently protected checkout."""

import argparse
import hashlib
import json
import re
import sqlite3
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
        or payload.get("kind") not in ("owner-policy-migration", "owner-policy-rollback")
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



# This isolated shadow ledger is never opened by the production application.
# The independent runner must own its storage, clock, trust pin and inputs.
# No candidate or GitHub-writable file can serve as the trusted state.
def _hex_digest(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def init_owner_shadow_ledger(db, *, policy_digest, signer_pin):
    """Explicit initial enrollment on an empty, externally owned database."""
    if not _hex_digest(policy_digest) or not _hex_digest(signer_pin):
        raise ValueError("Invalid trust root or baseline policy")
    if db.in_transaction:
        raise ValueError("Enrollment requires an isolated transaction")
    db.execute("BEGIN IMMEDIATE")
    try:
        if db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchone():
            raise ValueError("Ledger already initialized or not empty")
        db.execute("""CREATE TABLE owner_state (
            id INTEGER PRIMARY KEY CHECK(id=1), active TEXT NOT NULL,
            previous TEXT, signer_pin TEXT NOT NULL, epoch INTEGER NOT NULL)""")
        db.execute("""CREATE TABLE owner_challenge (
            nonce TEXT PRIMARY KEY, message BLOB NOT NULL, epoch INTEGER NOT NULL,
            prior TEXT NOT NULL, status TEXT NOT NULL
            CHECK(status IN ('pending','consumed','revoked')))""")
        db.execute("""CREATE TABLE owner_history (
            seq INTEGER PRIMARY KEY, event TEXT NOT NULL, nonce TEXT,
            occurred_at INTEGER, message BLOB, signature BLOB)""")
        db.execute("INSERT INTO owner_state VALUES (1, ?, NULL, ?, 0)",
                   (policy_digest, signer_pin))
        db.execute("INSERT INTO owner_history(event,message) VALUES ('enrolled',?)",
                   (policy_digest.encode("ascii"),))
        db.commit()
    except BaseException:
        db.rollback()
        raise


def _owner_state(db, pin):
    row = db.execute(
        "SELECT active,previous,signer_pin,epoch FROM owner_state WHERE id=1"
    ).fetchone()
    if row is None or not _hex_digest(pin) or row[2] != pin:
        raise ValueError("OWNER_TRUST_ROOT_UNVERIFIED")
    return row


def _owner_target_allowed(payload, state):
    target, kind = payload.get("policy_digest"), payload.get("kind")
    if not _hex_digest(target) or target == state[0]:
        return False
    if kind == "owner-policy-migration":
        return True
    return kind == "owner-policy-rollback" and target == state[1]


def _owner_transaction(db, operation):
    """Serialize check and state mutation; never commit a caller transaction."""
    if db.in_transaction:
        return ["OWNER_LEDGER_TRANSACTION_REQUIRED"]
    try:
        db.execute("BEGIN IMMEDIATE")
        errors = operation()
        if errors:
            db.rollback()
        else:
            db.commit()
        return errors
    except (sqlite3.Error, ValueError):
        db.rollback()
        return ["OWNER_LEDGER_UNAVAILABLE"]
    except BaseException:
        db.rollback()
        raise


def issue_owner_shadow_challenge(db, payload, *, signer_pin, now):
    """Store a trusted runner's exact challenge, not an approval."""
    def operation():
        state = _owner_state(db, signer_pin)
        if (
            not isinstance(payload, dict) or set(payload) != OWNER_BOOTSTRAP_FIELDS
            or payload.get("repo") != REPO or type(payload.get("pr")) is not int
            or payload["pr"] != PR or not _owner_target_allowed(payload, state)
            or not _hex_digest(payload.get("nonce"))
            or type(now) is not int or type(payload.get("issued_at")) is not int
            or type(payload.get("expires_at")) is not int
            or not (payload["issued_at"] <= now < payload["expires_at"])
            or not (0 < payload["expires_at"] - payload["issued_at"] <= 86400)
        ):
            return ["OWNER_CHALLENGE_INVALID"]
        nonce, message = payload["nonce"], owner_bootstrap_message(payload)
        if db.execute("SELECT 1 FROM owner_challenge WHERE nonce=?", (nonce,)).fetchone():
            return ["OWNER_NONCE_REPLAY"]
        db.execute("INSERT INTO owner_challenge VALUES (?,?,?,?,'pending')",
                   (nonce, message, state[3], state[0]))
        db.execute("""INSERT INTO owner_history(event,nonce,occurred_at,message)
                      VALUES ('issued',?,?,?)""", (nonce, now, message))
        return []
    return _owner_transaction(db, operation)


def revoke_owner_shadow_challenge(db, nonce, *, signer_pin, now):
    """Trusted runner cancellation; preserve history and never reuse the nonce."""
    def operation():
        _owner_state(db, signer_pin)
        if not _hex_digest(nonce) or type(now) is not int:
            return ["OWNER_CHALLENGE_INVALID"]
        changed = db.execute(
            "UPDATE owner_challenge SET status='revoked' WHERE nonce=? AND status='pending'",
            (nonce,),
        ).rowcount
        if changed != 1:
            return ["OWNER_CHALLENGE_NOT_PENDING"]
        db.execute("""INSERT INTO owner_history(event,nonce,occurred_at)
                      VALUES ('revoked',?,?)""", (nonce, now))
        return []
    return _owner_transaction(db, operation)


def consume_owner_shadow_challenge(db, payload, signature, *, expected,
                                   allowed_signers, signer_pin, now):
    """Atomic shadow transition only; does not alter real policy or GitHub."""
    def operation():
        state = _owner_state(db, signer_pin)
        if not isinstance(payload, dict) or not _hex_digest(payload.get("nonce")):
            return ["OWNER_BINDING_INVALID"]
        nonce = payload["nonce"]
        row = db.execute(
            "SELECT message,epoch,prior,status FROM owner_challenge WHERE nonce=?",
            (nonce,),
        ).fetchone()
        if row is None:
            return ["OWNER_CHALLENGE_UNKNOWN"]
        if row[3] == "consumed":
            return ["OWNER_NONCE_REPLAY"]
        if row[3] != "pending":
            return ["OWNER_CHALLENGE_REVOKED"]
        if row[1] != state[3] or row[2] != state[0]:
            return ["OWNER_CHALLENGE_STALE"]
        if not _owner_target_allowed(payload, state):
            return ["OWNER_TRANSITION_INVALID"]
        if row[0] != owner_bootstrap_message(payload):
            return ["OWNER_BINDING_INVALID"]
        errors = owner_bootstrap_errors(
            payload, signature, expected=expected, allowed_signers=allowed_signers,
            trusted_signers_sha256=signer_pin, now=now, consumed_nonces=frozenset(),
        )
        if errors:
            return errors
        updated = db.execute(
            "UPDATE owner_challenge SET status='consumed' WHERE nonce=? AND status='pending'",
            (nonce,),
        ).rowcount
        if updated != 1:
            return ["OWNER_NONCE_REPLAY"]
        previous = state[0] if payload["kind"] == "owner-policy-migration" else None
        updated = db.execute(
            "UPDATE owner_state SET active=?,previous=?,epoch=epoch+1 WHERE id=1 AND epoch=?",
            (payload["policy_digest"], previous, state[3]),
        ).rowcount
        if updated != 1:
            return ["OWNER_CHALLENGE_STALE"]
        db.execute("""INSERT INTO owner_history(event,nonce,occurred_at,message,signature)
                      VALUES (?,?,?,?,?)""",
                   (payload["kind"], nonce, now, row[0], signature))
        return []
    return _owner_transaction(db, operation)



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
