"""Transactional human confirmation of a server-generated BIFOR check.

The isolated HTTP adapter and any other caller must enforce authenticated manager RBAC, supply
trusted gallery revision and bind the exact intake payload. The writer must use
this SQLite connection and perform only transactional SQL (no external effects).
No auto-merge and no threshold-based identity authorization.
"""
import hashlib
import json
import secrets
from datetime import datetime, timezone


class CheckConflict(ValueError):
    pass


def payload_digest(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(',', ':'),
                                    ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def initialize(db):
    db.execute('''CREATE TABLE IF NOT EXISTS bifor_intake_checks (
        check_id TEXT PRIMARY KEY, request_key TEXT NOT NULL UNIQUE,
        request_digest TEXT NOT NULL, gallery_revision TEXT NOT NULL,
        model_version TEXT NOT NULL, candidates_json TEXT NOT NULL,
        created_by INTEGER NOT NULL, expires_at INTEGER NOT NULL,
        state TEXT NOT NULL CHECK(state IN ('NEEDS_REVIEW','CONFIRMED_NEW','CONFIRMED_EXISTING')),
        confirmed_by INTEGER, reason TEXT, decision_digest TEXT, result_animal_id INTEGER,
        confirmed_at INTEGER,
        CHECK ((state='NEEDS_REVIEW' AND result_animal_id IS NULL) OR
               (state<>'NEEDS_REVIEW' AND result_animal_id IS NOT NULL)))''')


    db.execute("""CREATE TABLE IF NOT EXISTS bifor_check_evidence (
        check_id TEXT PRIMARY KEY REFERENCES bifor_intake_checks(check_id),
        snapshot_json TEXT NOT NULL)""")


def _now():
    return int(datetime.now(timezone.utc).timestamp())


def _manager(user_id):
    # Existing application identifies manager as user 1. Never trust client IDs.
    if type(user_id) is not int or user_id != 1:
        raise PermissionError('Manager required')


def _transaction(db):
    if db.in_transaction:
        raise RuntimeError('Operation requires its own immediate transaction')
    db.execute('BEGIN IMMEDIATE')


def record_check(db, *, user_id, request_key, payload, gallery_revision, model_version,
                 candidate_ids, ttl_seconds=600, evidence=None):
    """Persist trusted candidate snapshot, never infer identity from scores."""
    _manager(user_id)
    if (not isinstance(request_key,str) or not 1<=len(request_key)<=128
            or not isinstance(gallery_revision,str) or not gallery_revision
            or not isinstance(model_version,str) or not model_version
            or type(ttl_seconds) is not int or not 1<=ttl_seconds<=3600
            or len(candidate_ids)>5 or any(type(i) is not int or i<=0 for i in candidate_ids)
            or len(set(candidate_ids))!=len(candidate_ids)):
        raise ValueError('Invalid check inputs')
    digest=payload_digest(payload)
    candidates=json.dumps(list(candidate_ids),separators=(',',':'))
    snapshot=json.dumps(evidence,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False) if evidence is not None else None
    _transaction(db)
    try:
        old=db.execute('SELECT check_id,request_digest,gallery_revision,model_version,candidates_json FROM bifor_intake_checks WHERE request_key=?',(request_key,)).fetchone()
        if old:
            if tuple(old[1:])!=(digest,gallery_revision,model_version,candidates):
                raise CheckConflict('Idempotency key reused with different check')
            saved=db.execute('SELECT snapshot_json FROM bifor_check_evidence WHERE check_id=?',(old[0],)).fetchone()
            if (saved[0] if saved else None)!=snapshot:
                raise CheckConflict('Idempotency key reused with different evidence')
            db.commit();return old[0]
        check_id=secrets.token_urlsafe(24)
        db.execute('''INSERT INTO bifor_intake_checks(check_id,request_key,request_digest,gallery_revision,model_version,candidates_json,created_by,expires_at,state) VALUES(?,?,?,?,?,?,?,?,'NEEDS_REVIEW')''',
                   (check_id,request_key,digest,gallery_revision,model_version,candidates,user_id,_now()+ttl_seconds))
        if snapshot is not None:
            db.execute('INSERT INTO bifor_check_evidence VALUES(?,?)',(check_id,snapshot))
        db.commit();return check_id
    except BaseException:
        db.rollback();raise


def confirm(db, *, user_id, check_id, payload, decision, existing_id, reason,
            current_revision, current_model, write_intake):
    """Recheck latest revision inside the same write transaction; consume once.

    current_revision(db) must include the latest gallery, animal/stay state and
    any unindexed intake relevant to duplicate checks. This is a required
    integration contract, not supplied by a client. write_intake(db, payload,
    existing_id) must use existing transactional intake/readmit rules.
    """
    _manager(user_id)
    if (decision not in ('new','existing') or not isinstance(reason,str)
            or not 1<=len(reason.strip())<=1000 or (decision=='new' and existing_id is not None)
            or (decision=='existing' and (type(existing_id) is not int or existing_id<=0))):
        raise ValueError('Explicit decision and reason required')
    digest=payload_digest(payload)
    decision_digest=payload_digest({'payload':digest,'decision':decision,'existing_id':existing_id,'reason':reason.strip()})
    _transaction(db)
    try:
        row=db.execute('''SELECT request_digest,gallery_revision,model_version,candidates_json,expires_at,state,decision_digest,result_animal_id FROM bifor_intake_checks WHERE check_id=?''',(check_id,)).fetchone()
        if row is None or row[0]!=digest:
            raise CheckConflict('Unknown check or changed payload')
        if row[5]!='NEEDS_REVIEW':
            if row[6]!=decision_digest:raise CheckConflict('Check already consumed')
            db.commit();return row[7]
        if row[4]<=_now() or row[1]!=current_revision(db) or row[2]!=current_model:
            raise CheckConflict('Stale check; rerun required')
        if decision=='existing' and existing_id not in json.loads(row[3]):
            raise CheckConflict('Existing animal was not a reviewed candidate')
        animal_id=write_intake(db,payload,existing_id)
        if type(animal_id) is not int or animal_id<=0 or (decision=='existing' and animal_id!=existing_id):
            raise ValueError('Invalid intake result')
        state='CONFIRMED_NEW' if decision=='new' else 'CONFIRMED_EXISTING'
        cur=db.execute('''UPDATE bifor_intake_checks SET state=?,confirmed_by=?,reason=?,decision_digest=?,result_animal_id=?,confirmed_at=? WHERE check_id=? AND state='NEEDS_REVIEW' ''',
                       (state,user_id,reason.strip(),decision_digest,animal_id,_now(),check_id))
        if cur.rowcount!=1:raise CheckConflict('Concurrent confirmation')
        db.commit();return animal_id
    except BaseException:
        db.rollback();raise
