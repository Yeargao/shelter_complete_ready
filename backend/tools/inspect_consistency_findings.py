"""Read-only diagnostic: inspect current consistency rules without refreshing or repairing."""
import argparse
import json
import sqlite3
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from consistency_audit import inspect


def diagnose(path, current=None, animal_id=None):
    current = current or datetime.now(ZoneInfo("Asia/Taipei")).date()
    with sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        query = "SELECT id FROM animals WHERE is_active=1"
        ids = db.execute(query + (" AND id=?" if animal_id is not None else "") + " ORDER BY id",
                         (animal_id,) if animal_id is not None else ()).fetchall()
        findings = []
        for row in ids:
            aid = row["id"]
            items, _ = inspect(db, aid, current)
            if not items:
                continue
            findings.extend(items)
        return {"date": current.isoformat(), "animals_checked": len(ids),
                "findings": findings, "write_operations": 0,
                "next_step": "核對來源紀錄與現行照護狀態；不得只依警示推定正確資料或自動修正。"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--date", type=date.fromisoformat)
    parser.add_argument("--animal-id", type=int)
    args = parser.parse_args()
    print(json.dumps(diagnose(args.database, args.date, args.animal_id), ensure_ascii=False, indent=2))
