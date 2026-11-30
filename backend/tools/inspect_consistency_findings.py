"""Read-only diagnostic: inspect current consistency rules without refreshing or repairing."""
import argparse
from contextlib import closing
import hashlib
import json
import sqlite3
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from consistency_audit import inspect


def source_evidence(db, aid):
    """Only selected non-note fields, no credentials or photos; tolerate older snapshots."""
    fields={
        "animals":("id",("id","name","is_active","intake_date","health_status","vaccinated","dewormed")),
        "vaccination_records":("animal_id",("animal_id","vaccine_type","administered_date","next_due_date","source")),
        "deworming_events":("animal_id",("animal_id","intake_date","completed_date","source")),
        "weekly_issues":("animal_id",("animal_id","task_id","resolved_at")),
        "weekly_tasks":("animal_id",("task_id","label","state","day","earliest","due")),
        "weekly_report_instances":("animal_id",("report_id","task_id","intake_date","result","reported_at","provenance","status")),
        "weekly_recovery_stays":("animal_id",("stay_id","intake_date","observed_at","closed_at","provenance")),
        "weekly_report_amendments":("animal_id",("request_id","task_id","report_id","status","original_result","proposed_result","created_at","applied_at")),
    }
    evidence={}
    for table,(key,columns) in fields.items():
        present={r[1] for r in db.execute("PRAGMA table_info("+table+")")}
        selected=[c for c in columns if c in present]
        if key not in present or not selected:continue
        query="SELECT "+",".join(selected)+" FROM "+table+" WHERE "+key+"=? ORDER BY "+",".join(selected)
        evidence[table]=[dict(row) for row in db.execute(query,(aid,))]
    return evidence

def diagnose(path, current=None, animal_id=None, include_evidence=False):
    current = current or datetime.now(ZoneInfo("Asia/Taipei")).date()
    with closing(sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        query = "SELECT id FROM animals WHERE is_active=1"
        ids = db.execute(query + (" AND id=?" if animal_id is not None else "") + " ORDER BY id",
                         (animal_id,) if animal_id is not None else ()).fetchall()
        findings = []
        evidence = []
        has_cache=bool(db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='consistency_cache'").fetchone())
        for row in ids:
            aid = row["id"]
            items, _ = inspect(db, aid, current)
            cached=None
            if include_evidence and has_cache:
                cached_row=db.execute("SELECT findings FROM consistency_cache WHERE animal_id=?",(aid,)).fetchone()
                if cached_row:
                    try:cached=json.loads(cached_row[0])
                    except (TypeError,ValueError):cached={"invalid_cache":True}
            if not items and not cached:continue
            findings.extend(items)
            if include_evidence:
                sources=source_evidence(db,aid)
                digest=hashlib.sha256(json.dumps(sources,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
                evidence.append({"animal_id":aid,"cached_findings":cached,"live_findings":items,
                    "cache_differs":cached is not None and cached!=items,"source_fingerprint":digest,"sources":sources})
        result={"date":current.isoformat(),"animals_checked":len(ids),"findings":findings,"write_operations":0,
                "next_step":"核對來源紀錄與現行照護狀態；不得只依警示推定正確資料或自動修正。"}
        if include_evidence:result["evidence"]=evidence
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--date", type=date.fromisoformat)
    parser.add_argument("--animal-id", type=int)
    parser.add_argument("--include-evidence",action="store_true",help="Include minimal source rows, cache comparison and fingerprint")
    args = parser.parse_args()
    print(json.dumps(diagnose(args.database, args.date, args.animal_id,args.include_evidence), ensure_ascii=False, indent=2))
