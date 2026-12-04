"""Read-only P17 review preflight. Run enforcement from an independently protected checkout."""

import argparse
import base64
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
OWNER_SCOPE_NAMESPACE = "p17-owner-document-scope-v1"
OWNER_ROTATION_NAMESPACE = "p17-owner-key-rotation-v1"
OWNER_BOOTSTRAP_FIELDS = {
    "kind", "repo", "pr", "base", "head", "policy_version", "policy_digest",
    "scope_digest", "evidence_digest", "nonce", "issued_at", "expires_at",
}


def owner_bootstrap_message(payload):
    return (json.dumps(payload, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")


def owner_payload_errors(payload, now, *, scope=False):
    """Shared structural validation at issue and consume."""
    fields = OWNER_BOOTSTRAP_FIELDS | ({"group"} if scope else set())
    kinds = ("owner-document-review",) if scope else ("owner-policy-migration", "owner-policy-rollback")
    if (
        not isinstance(payload, dict)
        or set(payload) != fields
        or payload.get("kind") not in kinds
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
    if scope and (not isinstance(payload["group"], str)
                  or not re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", payload["group"])):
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
    return []


def _owner_attestation_errors(payload, signature, *, expected, allowed_signers,
                              trusted_signers_sha256, now, consumed_nonces, scope):
    """Shadow verification only; a successful result is not release authority."""
    errors = owner_payload_errors(payload, now, scope=scope)
    if errors:
        return errors
    if owner_payload_errors(expected, now, scope=scope) or payload != expected:
        return ["OWNER_BINDING_INVALID"]
    if not isinstance(consumed_nonces, (set, frozenset)):
        return ["OWNER_REPLAY_LEDGER_UNAVAILABLE"]
    if payload["nonce"] in consumed_nonces:
        return ["OWNER_NONCE_REPLAY"]
    return _owner_signature_errors(
        payload, signature, allowed_signers=allowed_signers,
        trusted_signers_sha256=trusted_signers_sha256,
        namespace=OWNER_SCOPE_NAMESPACE if scope else OWNER_BOOTSTRAP_NAMESPACE,
    )


def _owner_signature_errors(payload, signature, *, allowed_signers,
                            trusted_signers_sha256, namespace):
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
                 "-n", namespace, "-s", str(sig)],
                input=owner_bootstrap_message(payload), capture_output=True,
                check=False, timeout=10,
            )
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return ["OWNER_VERIFIER_UNAVAILABLE"]
    return [] if result.returncode == 0 else ["OWNER_SIGNATURE_INVALID"]



def owner_bootstrap_errors(payload, signature, *, expected, allowed_signers,
                           trusted_signers_sha256, now, consumed_nonces):
    return _owner_attestation_errors(
        payload, signature, expected=expected, allowed_signers=allowed_signers,
        trusted_signers_sha256=trusted_signers_sha256, now=now,
        consumed_nonces=consumed_nonces, scope=False)


def owner_scope_errors(payload, signature, *, expected, allowed_signers,
                       trusted_signers_sha256, now, consumed_nonces):
    return _owner_attestation_errors(
        payload, signature, expected=expected, allowed_signers=allowed_signers,
        trusted_signers_sha256=trusted_signers_sha256, now=now,
        consumed_nonces=consumed_nonces, scope=True)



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
            prior TEXT NOT NULL, scope_snapshot TEXT,
            status TEXT NOT NULL CHECK(status IN ('pending','consumed','revoked')))""")
        db.execute("""CREATE TABLE owner_history (
            seq INTEGER PRIMARY KEY, event TEXT NOT NULL, nonce TEXT,
            occurred_at INTEGER, message BLOB, signature BLOB)""")
        db.execute("""CREATE TABLE owner_scope_review (
            seq INTEGER PRIMARY KEY, nonce TEXT UNIQUE NOT NULL, scope_group TEXT NOT NULL,
            policy_version TEXT NOT NULL, policy_digest TEXT NOT NULL, scope_digest TEXT NOT NULL,
            evidence_digest TEXT NOT NULL, epoch INTEGER NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('active','revoked')))""")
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
    if not _hex_digest(target):
        return False
    if kind == "owner-document-review":
        return target == state[0]
    if target == state[0]:
        return False
    if kind == "owner-policy-migration":
        return True
    return kind == "owner-policy-rollback" and target == state[1]


# The checkpoint belongs to an independently controlled store. A separate
# file alone is not an independent trust boundary; if both stores can be
# rolled back by the same actor, this design cannot establish freshness.
def owner_ledger_digest(db):
    """Hash the complete ledger, including schema, receipts, and history."""
    schema = db.execute(
        "SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name"
    ).fetchall()
    tables = {}
    for table, order in (("owner_state", "id"), ("owner_challenge", "nonce"),
                         ("owner_history", "seq"), ("owner_scope_review", "seq")):
        rows = db.execute("SELECT * FROM " + table + " ORDER BY " + order).fetchall()
        tables[table] = [
            [{"blob": value.hex()} if isinstance(value, bytes) else value for value in row]
            for row in rows
        ]
    return fingerprint({"schema": [list(row) for row in schema], "tables": tables})


def _owner_store_path(connection):
    """Require a dedicated persistent store without alternate SQL namespaces."""
    databases = connection.execute("PRAGMA database_list").fetchall()
    main = next((row[2] for row in databases if row[1] == "main"), "")
    if not main or any(row[1] not in ("main", "temp") for row in databases):
        raise ValueError("OWNER_ANCHOR_NOT_SEPARATE")
    # SQLite resolves unqualified names against TEMP before main. A stale
    # TEMP checkpoint could hide signer revocation or redirect durable writes.
    if connection.execute("SELECT 1 FROM sqlite_temp_master LIMIT 1").fetchone():
        raise ValueError("OWNER_STORE_TEMP_SCHEMA")
    return Path(main).resolve(strict=True)


def _anchor_separate(db, anchor_db):
    if db is anchor_db:
        raise ValueError("OWNER_ANCHOR_NOT_SEPARATE")
    if _owner_store_path(db).samefile(_owner_store_path(anchor_db)):
        raise ValueError("OWNER_ANCHOR_NOT_SEPARATE")


def _anchor_latest(anchor_db):
    row = anchor_db.execute(
        "SELECT seq,ledger_digest,signer_pin,disabled FROM owner_anchor_checkpoint "
        "ORDER BY seq DESC LIMIT 1"
    ).fetchone()
    if (row is None or type(row[0]) is not int or row[0] < 1
            or not _hex_digest(row[1]) or not _hex_digest(row[2])
            or row[3] not in (0, 1)):
        raise ValueError("OWNER_ANCHOR_INVALID")
    return row


def init_owner_rollback_anchor(db, anchor_db, *, signer_pin):
    """One-time explicit genesis enrollment; never bless a restored live ledger."""
    if db.in_transaction or anchor_db.in_transaction:
        raise ValueError("OWNER_LEDGER_TRANSACTION_REQUIRED")
    _anchor_separate(db, anchor_db)
    try:
        anchor_db.execute("BEGIN IMMEDIATE")
        db.execute("BEGIN IMMEDIATE")
        state = _owner_state(db, signer_pin)
        if (state[3] != 0 or state[1] is not None
                or db.execute("SELECT count(*) FROM owner_challenge").fetchone()[0]
                or db.execute("SELECT count(*) FROM owner_scope_review").fetchone()[0]
                or db.execute("SELECT event,nonce,message,signature FROM owner_history ORDER BY seq").fetchall()
                != [("enrolled", None, state[0].encode("ascii"), None)]):
            raise ValueError("OWNER_ANCHOR_REQUIRES_GENESIS")
        if anchor_db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchone():
            raise ValueError("OWNER_ANCHOR_ALREADY_INITIALIZED")
        anchor_db.execute("""CREATE TABLE owner_anchor_checkpoint (
            seq INTEGER PRIMARY KEY, ledger_digest TEXT NOT NULL,
            signer_pin TEXT NOT NULL, disabled INTEGER NOT NULL CHECK(disabled IN (0,1)),
            event TEXT NOT NULL)""")
        anchor_db.execute("INSERT INTO owner_anchor_checkpoint VALUES (1,?,?,0,'enrolled')",
                          (owner_ledger_digest(db), signer_pin))
        db.commit()
        anchor_db.commit()
    except BaseException:
        db.rollback()
        anchor_db.rollback()
        raise


def _anchor_error(db, anchor_db, signer_pin):
    row = _anchor_latest(anchor_db)
    if row[2] != signer_pin or not _hex_digest(signer_pin):
        return "OWNER_TRUST_ROOT_UNVERIFIED"
    if row[3]:
        return "OWNER_SIGNER_REVOKED"
    _owner_state(db, signer_pin)
    if row[1] != owner_ledger_digest(db):
        return "OWNER_LEDGER_ROLLBACK_OR_TAMPER"
    return None


def owner_anchor_revoke_signer(anchor_db, *, signer_pin):
    """Owner-controlled permanent stop, including when the ledger is damaged.

    This requires authority over the independent anchor store. No automatic
    re-enrollment or key rotation is permitted through this operation.
    """
    if anchor_db.in_transaction:
        return ["OWNER_LEDGER_TRANSACTION_REQUIRED"]
    try:
        _owner_store_path(anchor_db)
    except (OSError, sqlite3.Error, ValueError):
        return ["OWNER_ANCHOR_UNAVAILABLE"]
    try:
        anchor_db.execute("BEGIN IMMEDIATE")
        row = _anchor_latest(anchor_db)
        if row[2] != signer_pin or not _hex_digest(signer_pin):
            anchor_db.rollback()
            return ["OWNER_TRUST_ROOT_UNVERIFIED"]
        if row[3]:
            anchor_db.rollback()
            return ["OWNER_SIGNER_REVOKED"]
        anchor_db.execute("INSERT INTO owner_anchor_checkpoint VALUES (?,?,?,1,'signer-revoked')",
                          (row[0]+1, row[1], row[2]))
        anchor_db.commit()
        return []
    except (sqlite3.Error, ValueError):
        anchor_db.rollback()
        return ["OWNER_ANCHOR_UNAVAILABLE"]
    except BaseException:
        anchor_db.rollback()
        raise


def owner_recovery_inspection(*, ledger_path, anchor_path, expected_checkpoint, backup_path=None):
    """Inspect quiesced, independently controlled snapshots; never restore.

    The expected checkpoint must come from an independent monotonic source,
    not from the inspected anchor or candidate output. Matching a backup
    proves only its logical content, not authority to replay its challenges.
    """
    report = {"format": "p17-owner-recovery-inspection/v1",
              "status": "OWNER_RECOVERY_CHECKPOINT_REQUIRED",
              "anchor_matches": False, "ledger_matches": None, "backup_matches": None,
              "backup_status": "NOT_PROVIDED", "observed_checkpoint": None,
              "observed_ledger_digest": None, "observed_backup_digest": None,
              "recovery_authorized": False, "review_accepted": False,
              "release_authorized": False}
    fields = ("seq", "ledger_digest", "signer_pin", "disabled")
    if (not isinstance(expected_checkpoint, dict) or set(expected_checkpoint) != set(fields)
            or type(expected_checkpoint["seq"]) is not int or expected_checkpoint["seq"] < 1
            or not _hex_digest(expected_checkpoint["ledger_digest"])
            or not _hex_digest(expected_checkpoint["signer_pin"])
            or type(expected_checkpoint["disabled"]) is not int
            or expected_checkpoint["disabled"] not in (0, 1)):
        return report

    def open_snapshot(path):
        resolved = Path(path).resolve(strict=True)
        if not resolved.is_file():
            raise ValueError("Not a persistent snapshot")
        conn = sqlite3.connect(resolved.as_uri() + "?mode=ro", uri=True)
        try:
            conn.execute("PRAGMA query_only=ON")
            conn.execute("BEGIN")
            _owner_store_path(conn)
            if conn.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
                raise ValueError("Snapshot integrity check failed")
            return conn
        except BaseException:
            conn.close()
            raise

    def inspect_ledger(path, anchor_file, *, other_path=None):
        try:
            candidate = Path(path).resolve(strict=True)
            if candidate.samefile(anchor_file):
                return None, False, "STORE_ALIAS"
            if other_path is not None:
                try:
                    if candidate.samefile(other_path):
                        return None, False, "STORE_ALIAS"
                except FileNotFoundError:
                    pass
            conn = open_snapshot(candidate)
            try:
                digest = owner_ledger_digest(conn)
                matches = digest == expected_checkpoint["ledger_digest"]
                if matches:
                    _owner_state(conn, expected_checkpoint["signer_pin"])
                return digest, matches, "MATCH" if matches else "MISMATCH"
            finally:
                conn.close()
        except (OSError, sqlite3.Error, ValueError, TypeError):
            return None, False, "UNAVAILABLE"

    anchor = None
    try:
        anchor_file = Path(anchor_path).resolve(strict=True)
        anchor = open_snapshot(anchor_file)
        observed = dict(zip(fields, _anchor_latest(anchor)))
        report["observed_checkpoint"] = observed
        if observed != expected_checkpoint:
            report["status"] = "OWNER_RECOVERY_ANCHOR_MISMATCH"
            return report
        report["anchor_matches"] = True
        if observed["disabled"]:
            report["status"] = "OWNER_SIGNER_REVOKED"
            return report
        digest, matches, status = inspect_ledger(ledger_path, anchor_file)
        report["observed_ledger_digest"], report["ledger_matches"] = digest, matches
        report["status"] = ("OWNER_RECOVERY_CONSISTENT_SNAPSHOT" if matches else
                            "OWNER_RECOVERY_LEDGER_" + status)
        if backup_path is not None:
            digest, matches, status = inspect_ledger(backup_path, anchor_file, other_path=ledger_path)
            report["observed_backup_digest"], report["backup_matches"] = digest, matches
            report["backup_status"] = "MATCH_REVIEW_REQUIRED" if matches else status
        return report
    except (OSError, sqlite3.Error, ValueError, TypeError):
        report["status"] = "OWNER_RECOVERY_ANCHOR_UNAVAILABLE"
        return report
    finally:
        if anchor is not None:
            anchor.close()


def _owner_transaction(db, operation, *, anchor_db=None, signer_pin=None,
                       next_signer_pin=None):
    """Serialize writes; optional independent anchor for guarded shadow mode.

    Lock anchor before ledger, compare the prior checkpoint inside the
    transaction, and append a new checkpoint only after a valid operation.
    The two commits are deliberately fail-closed: if the second commit is
    interrupted after the first, the mismatch blocks all subsequent guarded
    reads/writes. Never reset the anchor from the ledger to recover.
    """
    if db.in_transaction or (anchor_db is not None and anchor_db.in_transaction):
        return ["OWNER_LEDGER_TRANSACTION_REQUIRED"]
    if next_signer_pin is not None and (anchor_db is None or not _hex_digest(next_signer_pin)
                                       or next_signer_pin == signer_pin):
        return ["OWNER_ROTATION_INVALID"]
    if anchor_db is not None:
        try:
            _anchor_separate(db, anchor_db)
        except (OSError, sqlite3.Error, ValueError):
            return ["OWNER_ANCHOR_UNAVAILABLE"]
    try:
        if anchor_db is not None:
            anchor_db.execute("BEGIN IMMEDIATE")
        db.execute("BEGIN IMMEDIATE")
        if anchor_db is not None:
            error = _anchor_error(db, anchor_db, signer_pin)
            if error:
                db.rollback()
                anchor_db.rollback()
                return [error]
        errors = operation()
        if errors:
            db.rollback()
            if anchor_db is not None:
                anchor_db.rollback()
            return errors
        if anchor_db is not None:
            prior = _anchor_latest(anchor_db)
            new_digest = owner_ledger_digest(db)
            if new_digest == prior[1]:
                raise ValueError("OWNER_ANCHOR_EXPECTED_MUTATION")
            pinned = signer_pin if next_signer_pin is None else next_signer_pin
            _owner_state(db, pinned)
            anchor_db.execute(
                "INSERT INTO owner_anchor_checkpoint VALUES (?,?,?,0,?)",
                (prior[0]+1, new_digest, pinned,
                 "advanced" if next_signer_pin is None else "signer-rotated"),
            )
        db.commit()
        if anchor_db is not None:
            anchor_db.commit()
        return []
    except (sqlite3.Error, ValueError):
        db.rollback()
        if anchor_db is not None:
            anchor_db.rollback()
            return ["OWNER_ANCHOR_UNAVAILABLE"]
        return ["OWNER_LEDGER_UNAVAILABLE"]
    except BaseException:
        db.rollback()
        if anchor_db is not None:
            anchor_db.rollback()
        raise


def _canonical_rotation_signer(trust):
    """A single canonical Ed25519 identity, not aliases or multiple keys."""
    if not isinstance(trust, bytes) or len(trust) > 256:
        return False
    match = re.fullmatch(rb"owner ssh-ed25519 ([A-Za-z0-9+/]+={0,2})\n", trust)
    if not match:
        return False
    try:
        blob = base64.b64decode(match[1], validate=True)
    except ValueError:
        return False
    return base64.b64encode(blob) == match[1] and len(blob) == 51 and blob.startswith(
        b"\x00\x00\x00\x0bssh-ed25519\x00\x00\x00\x20")


def rotate_owner_shadow_signer(db, anchor_db, payload, old_signature, new_signature, *,
                               expected, old_signers, new_signers, signer_pin,
                               next_signer_pin, now):
    """Planned dual-control rotation; never a recovery or release authorization.

    The external verifier independently constructs expected and pins both
    public identities. Both keys sign one exact anchored snapshot, in a
    separate namespace. A revoked or divergent store remains blocked.
    """
    fields = {"kind", "repo", "pr", "policy_digest", "ledger_digest", "epoch",
              "anchor_seq", "old_pin", "new_pin", "nonce", "issued_at", "expires_at"}
    if (not isinstance(payload, dict) or set(payload) != fields or not isinstance(expected, dict) or payload != expected
            or payload.get("kind") != "owner-key-rotation" or payload.get("repo") != REPO
            or type(payload.get("pr")) is not int or payload["pr"] != PR
            or any(not _hex_digest(payload[k]) for k in
                   ("policy_digest", "ledger_digest", "old_pin", "new_pin", "nonce"))
            or type(payload["epoch"]) is not int or payload["epoch"] < 0
            or type(payload["anchor_seq"]) is not int or payload["anchor_seq"] < 1
            or payload["old_pin"] != signer_pin or payload["new_pin"] != next_signer_pin
            or signer_pin == next_signer_pin):
        return ["OWNER_ROTATION_INVALID"]
    if any(type(expected[k]) is not type(payload[k]) for k in fields):
        return ["OWNER_ROTATION_INVALID"]
    issued, expires = payload["issued_at"], payload["expires_at"]
    if (type(now) is not int or type(issued) is not int or type(expires) is not int
            or not issued <= now < expires or not 0 < expires - issued <= 86400):
        return ["OWNER_ATTESTATION_EXPIRED"]
    if not _canonical_rotation_signer(old_signers) or not _canonical_rotation_signer(new_signers):
        return ["OWNER_TRUST_ROOT_UNVERIFIED"]

    def operation():
        state = _owner_state(db, signer_pin)
        checkpoint = _anchor_latest(anchor_db)
        if (payload["policy_digest"], payload["epoch"], payload["anchor_seq"],
                payload["ledger_digest"]) != (state[0], state[3], checkpoint[0], checkpoint[1]):
            return ["OWNER_ROTATION_STALE"]
        if anchor_db.execute("SELECT 1 FROM owner_anchor_checkpoint WHERE signer_pin=?",
                             (next_signer_pin,)).fetchone():
            return ["OWNER_ROTATION_RETIRED_SIGNER"]
        if db.execute("SELECT 1 FROM owner_history WHERE nonce=?", (payload["nonce"],)).fetchone():
            return ["OWNER_NONCE_REPLAY"]
        for signature, trust, pin in ((old_signature, old_signers, signer_pin),
                                      (new_signature, new_signers, next_signer_pin)):
            errors = _owner_signature_errors(
                payload, signature, allowed_signers=trust, trusted_signers_sha256=pin,
                namespace=OWNER_ROTATION_NAMESPACE)
            if errors:
                return errors
        updated = db.execute(
            "UPDATE owner_state SET signer_pin=?,epoch=epoch+1 WHERE id=1 AND signer_pin=? AND epoch=?",
            (next_signer_pin, signer_pin, state[3])).rowcount
        if updated != 1:
            return ["OWNER_ROTATION_STALE"]
        # Keep historical reviews and nonces; the new epoch invalidates all
        # prior authorizations. Store public verification material and signatures.
        proof = owner_bootstrap_message({"old_signers": old_signers.hex(),
                                        "new_signers": new_signers.hex(),
                                        "old_signature": old_signature.hex(),
                                        "new_signature": new_signature.hex()})
        db.execute("""INSERT INTO owner_history(event,nonce,occurred_at,message,signature)
                      VALUES ('owner-key-rotation',?,?,?,?)""",
                   (payload["nonce"], now, owner_bootstrap_message(payload), proof))
        return []

    return _owner_transaction(db, operation, anchor_db=anchor_db, signer_pin=signer_pin,
                              next_signer_pin=next_signer_pin)


def _owner_scope_snapshot(db, group, epoch):
    row = db.execute(
        "SELECT seq,status FROM owner_scope_review WHERE scope_group=? AND epoch=? ORDER BY seq DESC LIMIT 1",
        (group, epoch),
    ).fetchone()
    return f"{row[0]}:{row[1]}" if row else "0:none"


def issue_owner_shadow_challenge(db, payload, *, signer_pin, now, anchor_db=None):
    """Store a trusted runner's exact challenge, not an approval."""
    def operation():
        state = _owner_state(db, signer_pin)
        scope = isinstance(payload, dict) and payload.get("kind") == "owner-document-review"
        if owner_payload_errors(payload, now, scope=scope) or not _owner_target_allowed(payload, state):
            return ["OWNER_CHALLENGE_INVALID"]
        nonce, message = payload["nonce"], owner_bootstrap_message(payload)
        if (db.execute("SELECT 1 FROM owner_challenge WHERE nonce=?", (nonce,)).fetchone()
                or db.execute("SELECT 1 FROM owner_history WHERE event='owner-key-rotation' AND nonce=?",
                              (nonce,)).fetchone()):
            return ["OWNER_NONCE_REPLAY"]
        snapshot = _owner_scope_snapshot(db, payload["group"], state[3]) if scope else None
        db.execute("INSERT INTO owner_challenge VALUES (?,?,?,?,?,'pending')",
                   (nonce, message, state[3], state[0], snapshot))
        db.execute("""INSERT INTO owner_history(event,nonce,occurred_at,message)
                      VALUES ('issued',?,?,?)""", (nonce, now, message))
        return []
    return _owner_transaction(db, operation, anchor_db=anchor_db, signer_pin=signer_pin)


def revoke_owner_shadow_challenge(db, nonce, *, signer_pin, now, anchor_db=None):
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
    return _owner_transaction(db, operation, anchor_db=anchor_db, signer_pin=signer_pin)


def consume_owner_shadow_challenge(db, payload, signature, *, expected,
                                   allowed_signers, signer_pin, now, anchor_db=None):
    """Atomic shadow transition only; does not alter real policy or GitHub."""
    def operation():
        state = _owner_state(db, signer_pin)
        scope = isinstance(payload, dict) and payload.get("kind") == "owner-document-review"
        errors = owner_payload_errors(payload, now, scope=scope)
        if errors:
            return errors
        nonce = payload["nonce"]
        row = db.execute(
            "SELECT message,epoch,prior,status,scope_snapshot FROM owner_challenge WHERE nonce=?",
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
        if scope and row[4] != _owner_scope_snapshot(db, payload["group"], state[3]):
            return ["OWNER_CHALLENGE_STALE"]
        if not _owner_target_allowed(payload, state):
            return ["OWNER_TRANSITION_INVALID"]
        if row[0] != owner_bootstrap_message(payload):
            return ["OWNER_BINDING_INVALID"]
        verifier = owner_scope_errors if scope else owner_bootstrap_errors
        errors = verifier(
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
        if scope:
            event = db.execute("""INSERT INTO owner_history(event,nonce,occurred_at,message,signature)
                                  VALUES (?,?,?,?,?)""",
                               (payload["kind"], nonce, now, row[0], signature))
            db.execute("""INSERT INTO owner_scope_review VALUES (?,?,?,?,?,?,?,?,'active')""",
                       (event.lastrowid, nonce, payload["group"], payload["policy_version"],
                        payload["policy_digest"], payload["scope_digest"],
                        payload["evidence_digest"], state[3]))
            return []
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
    return _owner_transaction(db, operation, anchor_db=anchor_db, signer_pin=signer_pin)



def owner_scope_receipt_status(db, *, group, policy_version, policy_digest,
                               scope_digest, evidence_digest, signer_pin):
    """One SQLite snapshot; the result is not a reusable release authorization."""
    try:
        row = db.execute(
            """SELECT s.active,s.signer_pin,r.policy_version,r.policy_digest,
                      r.scope_digest,r.evidence_digest,r.status
               FROM owner_state s LEFT JOIN owner_scope_review r
                 ON r.seq=(SELECT MAX(x.seq) FROM owner_scope_review x
                           WHERE x.scope_group=? AND x.epoch=s.epoch)
               WHERE s.id=1""", (group,),
        ).fetchone()
        if row is None or not _hex_digest(signer_pin) or row[1] != signer_pin:
            return "OWNER_LEDGER_UNAVAILABLE"
        if policy_digest != row[0]:
            return "OWNER_SCOPE_POLICY_STALE"
        if row[6] is None:
            return "OWNER_SCOPE_REVIEW_REQUIRED"
        if row[6] != "active":
            return "OWNER_SCOPE_REVOKED"
        if tuple(row[2:6]) != (policy_version, policy_digest, scope_digest, evidence_digest):
            return "OWNER_SCOPE_STALE"
        return "OWNER_SCOPE_REVIEW_RECORDED"
    except (sqlite3.Error, ValueError):
        return "OWNER_LEDGER_UNAVAILABLE"


def owner_anchored_scope_receipt_status(db, anchor_db, *, group, policy_version,
                                        policy_digest, scope_digest, evidence_digest, signer_pin):
    """Check independent freshness and the scope in the same guarded snapshot."""
    if db.in_transaction or anchor_db.in_transaction:
        return "OWNER_LEDGER_TRANSACTION_REQUIRED"
    try:
        _anchor_separate(db, anchor_db)
    except (OSError, sqlite3.Error, ValueError):
        return "OWNER_ANCHOR_UNAVAILABLE"
    try:
        anchor_db.execute("BEGIN IMMEDIATE")
        db.execute("BEGIN IMMEDIATE")
        error = _anchor_error(db, anchor_db, signer_pin)
        if error:
            return error
        return owner_scope_receipt_status(
            db, group=group, policy_version=policy_version, policy_digest=policy_digest,
            scope_digest=scope_digest, evidence_digest=evidence_digest, signer_pin=signer_pin,
        )
    except (sqlite3.Error, ValueError):
        return "OWNER_ANCHOR_UNAVAILABLE"
    finally:
        db.rollback()
        anchor_db.rollback()



def revoke_owner_scope_receipt(db, nonce, *, signer_pin, now, anchor_db=None):
    """Trusted runner cancellation of an accepted scope, preserving evidence."""
    def operation():
        _owner_state(db, signer_pin)
        if not _hex_digest(nonce) or type(now) is not int:
            return ["OWNER_CHALLENGE_INVALID"]
        changed = db.execute(
            "UPDATE owner_scope_review SET status='revoked' WHERE nonce=? AND status='active'",
            (nonce,),
        ).rowcount
        if changed != 1:
            return ["OWNER_SCOPE_NOT_ACTIVE"]
        db.execute("""INSERT INTO owner_history(event,nonce,occurred_at)
                      VALUES ('scope-revoked',?,?)""", (nonce, now))
        return []
    return _owner_transaction(db, operation, anchor_db=anchor_db, signer_pin=signer_pin)



def owner_review_packet(report, *, expected_base, expected_head):
    """Prepare unsigned inspection material, not a trust root or approval.

    Candidate CI may produce this artifact even while review gates fail.
    An independently controlled verifier must recompute and inspect the
    underlying Git/Graphify audit; hashes alone do not establish authority.
    """
    shadow = report["governance"]
    plan = shadow["operational_shadow"]
    graph = report["graphify"]
    state = report["active_state"]
    if (
        not all(isinstance(x, str) and re.fullmatch(r"[0-9a-f]{40}", x)
                for x in (expected_base, expected_head))
        or expected_base == expected_head
        or (report["base"], report["revision"]) != (expected_base, expected_head)
        or (shadow["base"], shadow["head"]) != (expected_base, expected_head)
        or state.get("Active branch") != BRANCH or state.get("Active PR") != str(PR)
    ):
        raise ValueError("OWNER_PACKET_CANDIDATE_MISMATCH")
    if (
        graph["status"] != "fresh" or graph["target_sha"] != expected_head
        or not _hex_digest(graph["source_fingerprint"])
        or shadow["graph_verified"] is not True
    ):
        raise ValueError("OWNER_PACKET_GRAPH_UNVERIFIED")
    if (
        shadow["mode"] != "shadow" or plan["mode"] != "shadow-only"
        or shadow["release_authorized"] is not False
        or plan["release_authorized"] is not False
        or plan["operational_authorized"] is not False
        or plan["independent_research_unchanged"] is not True
        or not _hex_digest(shadow["policy_digest"])
        or plan["policy_digest"] != shadow["policy_digest"]
    ):
        raise ValueError("OWNER_PACKET_UNEXPECTED_AUTHORITY")

    def indexed(rows, key):
        result = {row[key]: row for row in rows}
        if len(result) != len(rows) or not all(
            isinstance(name, str) and name for name in result
        ):
            raise ValueError("OWNER_PACKET_DUPLICATE_OR_INVALID_GROUP")
        return result

    legacy = indexed(report["groups"], "id")
    scoped = indexed(shadow["groups"], "group")
    proposed = indexed(plan["requirements"], "group")
    pending = indexed(report["pending"], "id")
    if not legacy or set(legacy) != set(scoped) or set(legacy) != set(proposed) or not set(pending) <= set(legacy):
        raise ValueError("OWNER_PACKET_GROUP_MISMATCH")
    groups = []
    for gid, group in sorted(legacy.items()):
        impact, route = scoped[gid], proposed[gid]
        if (
            group["document"] != impact["document"]
            or not isinstance(group["document_blob"], str)
            or not re.fullmatch(r"[0-9a-f]{40}", group["document_blob"])
            or not _hex_digest(group["source_fingerprint"])
            or not _hex_digest(impact["scope_digest"])
            or route["scope_digest"] != impact["scope_digest"]
            or route["source_fingerprint"] != group["source_fingerprint"]
            or route["document_blob"] != group["document_blob"]
            or group["state"] != impact["legacy_state"]
            or route["legacy_state"] != group["state"]
            or route["review_accepted"] is not False or route["evidence_digest"] is not None
            or (gid in pending) != (group["state"] != "CURRENT")
        ):
            raise ValueError("OWNER_PACKET_SCOPE_MISMATCH: " + gid)
        if gid in pending and any(
            pending[gid][key] != group[key]
            for key in ("document", "document_blob", "source_fingerprint")
        ):
            raise ValueError("OWNER_PACKET_PENDING_MISMATCH: " + gid)
        groups.append({
            "group": gid, "document": group["document"], "class": impact["class"],
            "document_blob": group["document_blob"],
            "source_fingerprint": group["source_fingerprint"],
            "scope_digest": impact["scope_digest"],
            "legacy_state": group["state"], "impact": impact["impact"],
            "route": route["route"], "reason_codes": impact["reason_codes"],
            "authorities": group["authorities"], "dependencies": group["dependencies"],
            "required_tests": route["required_tests"],
            "pr_changed_sources": impact["changed_sources"],
            "baseline_changed_sources": pending.get(gid, {}).get("changed_sources", []),
            "affected_contracts": impact["affected_contracts"],
            "graph_leads": impact["graph_leads"],
            "review_accepted": False,
        })
    if not _hex_digest(report["coverage_fingerprint"]):
        raise ValueError("OWNER_PACKET_COVERAGE_INVALID")
    from document_sync import final_errors

    packet = {
        "format": "p17-unsigned-owner-review/v1", "repo": REPO, "pr": PR,
        "base": expected_base, "head": expected_head,
        "policy_version": shadow["policy_version"], "policy_digest": shadow["policy_digest"],
        "scope_marker": binding(report), "audit_digest": fingerprint(report),
        "graphify": graph, "active_state": state, "groups": groups,
        "governance_changes": shadow["governance_changes"],
        "unresolved_sources": shadow["unresolved_sources"],
        "coverage_fingerprint": report["coverage_fingerprint"],
        "legacy_coverage_reviewed": report["coverage_reviewed"],
        "coverage_review_required": plan["coverage_review_required"],
        "graph_impact": report.get("graph_impact", {}),
        "protected_review": report["protected_review"],
        "unreviewed_deletions": report["unreviewed_deletions"],
        "ordinary_errors": sorted(set(report["errors"])),
        "strict_errors": sorted(set(report["errors"] + final_errors(report))),
        "provenance": "CANDIDATE_AUDIT_UNTRUSTED",
        "independent_recomputation_required": True,
        "review_accepted": False, "operational_authorized": False,
        "release_authorized": False,
    }
    packet["packet_digest"] = fingerprint(packet)
    return packet



def recompute_owner_review_packet(*, expected_base, expected_head, index, candidate_packet=None):
    """Re-run the same audit on Git objects using an independently built index.

    Run this from an owner-reviewed, separately pinned verifier installation.
    This function cannot establish that its own code, Git store, or index is
    independently controlled. Equality is evidence consistency, not approval.
    """
    if (
        not all(isinstance(x, str) and re.fullmatch(r"[0-9a-f]{40}", x)
                for x in (expected_base, expected_head))
        or expected_base == expected_head
    ):
        raise ValueError("OWNER_PACKET_CANDIDATE_MISMATCH")
    from document_sync import audit

    actual = audit(expected_head, expected_base, index=index,
                   expected_branch=BRANCH, expected_pr=PR)
    if actual["graphify"].get("source_sha") != expected_head:
        raise ValueError("OWNER_PACKET_GRAPH_UNVERIFIED")
    packet = owner_review_packet(actual, expected_base=expected_base, expected_head=expected_head)
    if candidate_packet is not None and candidate_packet != packet:
        raise ValueError("OWNER_PACKET_RECOMPUTATION_MISMATCH")
    return packet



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


def candidate_runs(runs, base, head):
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
        if path in paths and (run["id"], run.get("run_attempt", 0)) > (
            latest.get(path, {}).get("id", 0), latest.get(path, {}).get("run_attempt", 0)
        ):
            latest[path] = run
    return paths, latest


def check_runs(runs, base, head):
    paths, latest = candidate_runs(runs, base, head)
    return sorted(
        path
        for path in paths
        if latest.get(path, {}).get("status") != "completed"
        or latest[path].get("conclusion") != "success"
    )


# Candidate contract; a trusted runner must pin this version externally.
_JOB_CONTRACT = {
    "chat-agent-regression": ("frontend", "backend", "historical-v2-evaluation"),
    "reversible-care-regression": ("frontend", "backend"),
    "chatbot-hybrid-scenarios": ("isolated (llm_first)", "isolated (rule_based)",
                                 "isolated (hybrid)", "paired-analysis"),
    "chatbot-semantic-pilot": ("pilot", "mock-workflow (llm_first)",
                               "mock-workflow (rule_based)", "mock-workflow (hybrid)",
                               "paired-analysis"),
    "chatbot-natural-language-candidate": ("candidate-baseline",),
    "chatbot-isolated-browser": ("browser",),
    "chatbot-research-validation": (
        "budget-contract", "dry-run (100)", "dry-run (1000)", "dry-run (10000)",
        "fixed-baselines (9d76b85808e031f1a3ffd083c28535c79150dbf0)",
        "fixed-baselines (2ff70dc33014df37bafd3321f6abec5ea35f754e)",
        "visual", "historical-analysis",
    ),
    "n3-ux": ("responsive-baseline", "schedule-drag-paired"),
    "document-consistency": ("consistency",),
    "graphify-index": ("build",),
    "deployment-gate": ("plan", "frontend-build"),
    "amendment-contract-acceptance": (
        "contract", "offline-hybrid (llm_first)", "offline-hybrid (rule_based)",
        "offline-hybrid (hybrid)",
    ),
}
_JOB_SKIPPED = {
    "chat-agent-regression": ("real-gemini",),
    "graphify-index": ("publish",),
    "deployment-gate": ("evidence",),
}


def job_contract():
    return {
        ".github/workflows/" + name + ".yml": {
            **{job: "success" for job in jobs},
            **{job: "skipped" for job in _JOB_SKIPPED.get(name, ())},
        }
        for name, jobs in _JOB_CONTRACT.items()
    }


def check_job_evidence(run, result, expected, head):
    """Fail closed on missing, duplicate, skipped or wrong-attempt evidence."""
    errors = []
    rows = result.get("jobs")
    if (
        type(run.get("id")) is not int or type(run.get("run_attempt")) is not int
        or run["run_attempt"] < 1 or run.get("head_sha") != head
        or not isinstance(rows, list) or result.get("total_count") != len(rows)
    ):
        return ["CHECK_JOB_INVENTORY_INVALID"]
    actual = {}
    ids = set()
    for job in rows:
        name, jid = job.get("name"), job.get("id")
        if (
            not isinstance(name, str) or type(jid) is not int
            or name in actual or jid in ids
            or job.get("head_sha") != head or job.get("run_id") != run["id"]
            or job.get("run_attempt") != run["run_attempt"]
            or job.get("status") != "completed"
        ):
            errors.append("CHECK_JOB_IDENTITY_INVALID")
            continue
        actual[name] = job.get("conclusion")
        ids.add(jid)
    for name in sorted(actual.keys() | expected.keys()):
        if name not in actual or name not in expected or actual[name] != expected[name]:
            errors.append("CHECK_JOB_REQUIRED: " + name)
    return sorted(set(errors))


def collect_job_evidence(runs, base, head):
    """Read exact attempts, without posting any check or release receipt."""
    paths, latest = candidate_runs(runs, base, head)
    contract = job_contract()
    if set(contract) != paths:
        return ["CHECK_JOB_CONTRACT_MISMATCH"], {}
    errors, evidence = [], {}
    for path in sorted(paths):
        run = latest.get(path)
        if not run or run.get("status") != "completed" or run.get("conclusion") != "success":
            errors.append("CHECK_REQUIRED: " + path)
            continue
        attempt, run_id = run.get("run_attempt"), run.get("id")
        if type(attempt) is not int or attempt < 1 or type(run_id) is not int:
            errors.append("CHECK_JOB_INVENTORY_INVALID: " + path)
            continue
        result = api(f"actions/runs/{run_id}/attempts/{attempt}/jobs?per_page=100")
        job_errors = check_job_evidence(run, result, contract[path], head)
        errors.extend(path + ": " + error for error in job_errors)
        if not job_errors:
            evidence[path] = {
                "run_id": run_id, "attempt": attempt, "head": head,
                "jobs": sorted(
                    [{"name": j["name"], "id": j["id"], "conclusion": j.get("conclusion")}
                     for j in result["jobs"]], key=lambda j: (j["name"], j["id"]),
                ),
            }
    return errors, evidence


def run_inventory_binding(runs, base, head):
    _, latest = candidate_runs(runs, base, head)
    return fingerprint({p: [r["id"], r.get("run_attempt"), r.get("status"),
                             r.get("conclusion")] for p, r in latest.items()})


def inspect_owner_branch_protection(protection, *, context, app_id):
    """Classic branch-protection evidence only, never an Owner or release approval.

    The expected context and GitHub App ID must come from the independently
    protected verifier configuration, not the candidate or the live response.
    Missing or ambiguous settings are blocking. Existing legacy gate stays intact.
    """
    errors = []
    if (not isinstance(context, str) or not context.strip() or context != context.strip()
            or type(app_id) is not int or app_id <= 0):
        errors.append("OWNER_CHECK_IDENTITY_REQUIRED")
    if not isinstance(protection, dict):
        errors.append("OWNER_BRANCH_PROTECTION_UNAVAILABLE")
        protection = {}
    def flag(section, key="enabled"):
        value = protection.get(section)
        return value.get(key) if isinstance(value, dict) else None
    if flag("enforce_admins") is not True:
        errors.append("OWNER_ADMIN_ENFORCEMENT_REQUIRED")
    if flag("allow_force_pushes") is not False:
        errors.append("OWNER_FORCE_PUSH_NOT_PROVEN_DISABLED")
    if flag("allow_deletions") is not False:
        errors.append("OWNER_BRANCH_DELETION_NOT_PROVEN_DISABLED")
    status = protection.get("required_status_checks")
    if not isinstance(status, dict) or status.get("strict") is not True:
        errors.append("OWNER_STRICT_STATUS_CHECKS_REQUIRED")
    checks = status.get("checks") if isinstance(status, dict) else None
    if not isinstance(checks, list) or any(not isinstance(row, dict) for row in checks):
        errors.append("OWNER_CHECK_INVENTORY_UNAVAILABLE")
    else:
        matches = [row for row in checks if row.get("context") == context]
        if (len(matches) != 1 or type(matches[0].get("app_id")) is not int
                or matches[0]["app_id"] != app_id or type(app_id) is not int or app_id <= 0):
            errors.append("OWNER_REQUIRED_APP_CHECK_MISSING_OR_AMBIGUOUS")
    pr = protection.get("required_pull_request_reviews")
    if not isinstance(pr, dict):
        errors.append("OWNER_PULL_REQUEST_REQUIRED")
    else:
        bypass = pr.get("bypass_pull_request_allowances")
        # Require explicit empty actor lists; an incomplete response is not proof.
        if not isinstance(bypass, dict) or any(
            bypass.get(kind) != [] for kind in ("users", "teams", "apps")
        ):
            errors.append("OWNER_PR_BYPASS_NOT_PROVEN_DISABLED")
    return {"format": "p17-owner-classic-branch-protection/v1", "repo": REPO,
            "branch": "main", "expected_context": context, "expected_app_id": app_id,
            "errors": sorted(set(errors)), "classic_protection_matches": not errors,
            "independent_verifier_required": True, "ruleset_review_required": True,
            "review_accepted": False, "release_authorized": False}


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
    job_errors, job_evidence = collect_job_evidence(runs["workflow_runs"], base, head)
    errors.extend(job_errors)
    inventory = run_inventory_binding(runs["workflow_runs"], base, head)
    errors.extend(report["errors"])
    from document_sync import final_errors

    errors.extend(final_errors(report))
    if not report["governance"]["graph_verified"]:
        errors.append("GRAPH_INDEX_STALE")
    refreshed_runs = api("actions/runs?head_sha=" + head + "&event=pull_request&per_page=100")
    if (refreshed_runs["total_count"] != len(refreshed_runs["workflow_runs"])
            or inventory != run_inventory_binding(refreshed_runs["workflow_runs"], base, head)):
        errors.append("CHECK_REQUIRED: workflow inventory changed during preflight")
    refreshed = api("pulls/17")
    if (refreshed["base"]["sha"], refreshed["head"]["sha"]) != (base, head):
        errors.append("REVIEW_STALE: PR changed during preflight")
    return {
        "base": base,
        "head": head,
        "scope_marker": marker,
        "github_reviews": len(reviews),
        "job_evidence": job_evidence,
        "errors": sorted(set(errors)),
        "mode": "read-only preflight",
        "release_authorized": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--prepare-owner-packet", action="store_true",
                       help="export unsigned review material; never authorizes")
    modes.add_argument("--recompute-owner-packet", action="store_true",
                       help="recompute unsigned material from exact Git objects and fresh index")
    modes.add_argument("--inspect-owner-recovery", action="store_true",
                       help="read-only recovery snapshot inspection; never authorizes")
    modes.add_argument("--inspect-owner-branch-protection", action="store_true",
                       help="read-only classic branch rule diagnostic; never authorizes")
    parser.add_argument("--required-check-context")
    parser.add_argument("--required-check-app-id", type=int)
    parser.add_argument("--ledger-snapshot", type=Path)
    parser.add_argument("--anchor-snapshot", type=Path)
    parser.add_argument("--backup-snapshot", type=Path)
    parser.add_argument("--trusted-checkpoint", type=Path)
    parser.add_argument("--index", type=Path)
    parser.add_argument("--compare-owner-packet", type=Path)
    parser.add_argument("--expected-base")
    parser.add_argument("--expected-head")
    args = parser.parse_args()
    recovery_args = (args.ledger_snapshot, args.anchor_snapshot, args.backup_snapshot,
                     args.trusted_checkpoint)
    identity_args = (args.required_check_context, args.required_check_app_id)
    if args.inspect_owner_branch_protection:
        if (not all(value is not None for value in identity_args)
                or any(recovery_args)
                or any((args.registry, args.index, args.compare_owner_packet,
                        args.expected_base, args.expected_head))):
            parser.error("branch inspection requires independently pinned context and App ID")
        try:
            protection = api("branches/main/protection")
        except (OSError, ValueError, TypeError, subprocess.CalledProcessError):
            protection = None
        report = inspect_owner_branch_protection(
            protection, context=args.required_check_context, app_id=args.required_check_app_id)
        try:
            with args.output.open("x", encoding="utf-8") as output:
                output.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
        except OSError:
            return 2
        print(json.dumps(report))
        return int(bool(report["errors"]))
    if any(value is not None for value in identity_args):
        parser.error("required check identity arguments require branch inspection")
    if args.inspect_owner_recovery:
        if (not all((args.ledger_snapshot, args.anchor_snapshot, args.trusted_checkpoint))
                or any((args.registry, args.index, args.compare_owner_packet,
                        args.expected_base, args.expected_head))):
            parser.error("recovery inspection requires ledger/anchor snapshots and an independent checkpoint")
        try:
            report = owner_recovery_inspection(
                ledger_path=args.ledger_snapshot, anchor_path=args.anchor_snapshot,
                backup_path=args.backup_snapshot,
                expected_checkpoint=json.loads(args.trusted_checkpoint.read_text(encoding="utf-8")))
            with args.output.open("x", encoding="utf-8") as output:
                output.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
        except (OSError, ValueError, TypeError):
            print(json.dumps({"status": "OWNER_RECOVERY_INSPECTION_UNAVAILABLE",
                              "recovery_authorized": False, "release_authorized": False}))
            return 2
        print(json.dumps(report))
        # Export success is not recovery authorization. A blocked or
        # divergent state returns nonzero even with a matching backup.
        return 0 if report["status"] == "OWNER_RECOVERY_CONSISTENT_SNAPSHOT" else 1
    if any(recovery_args):
        parser.error("snapshot/checkpoint arguments require --inspect-owner-recovery")
    if args.prepare_owner_packet or args.recompute_owner_packet:
        if not args.expected_base or not args.expected_head:
            parser.error("owner packet requires explicit expected base and head")
        if args.recompute_owner_packet:
            if args.registry or not args.index:
                parser.error("recompute requires --index, not a candidate registry")
        elif not args.registry or args.index or args.compare_owner_packet:
            parser.error("prepare requires --registry; index/comparison require recompute")
        try:
            if args.recompute_owner_packet:
                candidate = (json.loads(args.compare_owner_packet.read_text(encoding="utf-8"))
                             if args.compare_owner_packet else None)
                packet = recompute_owner_review_packet(
                    expected_base=args.expected_base, expected_head=args.expected_head,
                    index=args.index, candidate_packet=candidate)
            else:
                packet = owner_review_packet(json.loads(args.registry.read_text()),
                                             expected_base=args.expected_base,
                                             expected_head=args.expected_head)
            # No overwrite: do not accidentally replace a prior packet or receipt.
            with args.output.open("x", encoding="utf-8") as output:
                output.write(json.dumps(packet, indent=2, ensure_ascii=False, sort_keys=True) + "\n")
        except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
            print(json.dumps({"errors": ["CHECK_EXECUTION_ERROR: " + str(exc)],
                              "release_authorized": False}))
            return 2
        print(json.dumps({"format": packet["format"], "head": packet["head"],
                          "packet_digest": packet["packet_digest"],
                          "review_accepted": False, "release_authorized": False}))
        return 0
    if args.expected_base or args.expected_head or args.index or args.compare_owner_packet:
        parser.error("expected base/head and index/comparison are only used for unsigned packet modes")
    if not args.registry:
        parser.error("--registry is required for preflight")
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
