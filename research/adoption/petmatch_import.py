"""Create a new isolated 80-dog SQLite database; never modify an existing shelter DB.

Old DB remains intact. Existing backend init will create the ordinary care
schema on first start; unknown medical facts create normal rule-derived tasks.
"""
import argparse
import hashlib
import json
import os
import random
import sqlite3
import sys
import tempfile
from datetime import date,datetime,timedelta
from zoneinfo import ZoneInfo
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"backend"))
from petmatch import VERSION as SCHEMA_VERSION,FIELDS as FEATURE_NAMES,validate_features as vector,SOURCE,SOURCE_VERSION as VERSION,SOURCE_BLOB

def import_demo(manifest_path, destination, intake_reference):
    raw=manifest_path.read_bytes()
    digest=hashlib.sha256(raw).hexdigest()
    m=json.loads(raw)
    if m["source_dataset"]!=SOURCE or m["source_version"]!=VERSION or m["feature_schema_version"]!=SCHEMA_VERSION or m["feature_names"]!=list(FEATURE_NAMES) or m["source_blob"]!=SOURCE_BLOB:
        raise ValueError("Unrecognized manifest")
    rows=m["records"]
    ids=[r["source_record_id"] for r in rows]
    if len(rows)!=80 or len(set(ids))!=80 or any(not i for i in ids):
        raise ValueError("Expected 80 unique source IDs")
    # Isolated path and no overwrites, even if a production env var was set.
    destination=destination.resolve()
    if destination.suffix!=".sqlite3" or not destination.name.startswith("petmatch-demo-"):
        raise ValueError("Destination must be a new petmatch-demo-*.sqlite3")
    if destination==Path(os.environ.get("SHELTER_DB_PATH","/nonexistent")).resolve() or destination==(ROOT/"backend/showcase.sqlite3").resolve():
        raise ValueError("Refusing active or seed DB destination")
    if intake_reference>datetime.now(ZoneInfo("Asia/Taipei")).date():raise ValueError("Future intake date")
    if destination.exists():
        with sqlite3.connect(destination.as_uri()+"?mode=ro",uri=True) as db:
            found=db.execute("SELECT manifest_sha256,intake_reference FROM adoption_demo_import").fetchone()
            count=db.execute("SELECT COUNT(*) FROM adoption_dog_features").fetchone()[0]
            if found==(digest,intake_reference.isoformat()) and count==80:
                return {"created":False,"count":80,"manifest_sha256":digest}
        raise FileExistsError("Existing destination differs; never overwrite")
    destination.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=destination.parent,suffix=".sqlite3");os.close(fd)
    rng=random.Random(m["seed"])
    try:
        db=sqlite3.connect(tmp)
        try:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("BEGIN IMMEDIATE")
            db.execute("""CREATE TABLE animals (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, species TEXT NOT NULL, breed TEXT, age_months INTEGER, sex TEXT, health_status TEXT, vaccinated TEXT, sterilized TEXT, dewormed TEXT, intake_date TEXT, photo_url TEXT)""")
            db.execute("""CREATE TABLE adoption_dog_features (animal_id INTEGER PRIMARY KEY REFERENCES animals(id), source_dataset TEXT NOT NULL, source_version TEXT NOT NULL, source_record_id TEXT NOT NULL UNIQUE, feature_schema_version TEXT NOT NULL, features_json TEXT NOT NULL, coverage_json TEXT NOT NULL, observation_date TEXT, simulated_fields_json TEXT NOT NULL)""")
            db.execute("CREATE TABLE adoption_demo_import (manifest_sha256 TEXT PRIMARY KEY,intake_reference TEXT NOT NULL)")
            db.execute("INSERT INTO adoption_demo_import VALUES (?,?)",(digest,intake_reference.isoformat()))
            for i,r in enumerate(rows,1):
                vector(r["features"])
                if r["sex"] not in ("male","female","unknown") or r["sterilized"] not in ("yes","no","unknown"):
                    raise ValueError("Invalid source demographics")
                age=r["age_months"]
                if age is not None and (type(age)!=int or not 0<=age<=420):raise ValueError("Invalid age")
                intake=(intake_reference-timedelta(days=rng.randrange(1,91))).isoformat()
                # Unknown clinical facts do not invent completed vaccine/deworm records.
                cur=db.execute("INSERT INTO animals (name,species,breed,age_months,sex,health_status,vaccinated,sterilized,dewormed,intake_date) VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (f"展示犬{i:03}","dog",r["breed"],age,r["sex"],"unknown","unknown",r["sterilized"],"unknown",intake))
                db.execute("INSERT INTO adoption_dog_features VALUES (?,?,?,?,?,?,?,?,?)",
                    (cur.lastrowid,SOURCE,VERSION,r["source_record_id"],SCHEMA_VERSION,
                     json.dumps(r["features"],allow_nan=False),json.dumps(r["coverage"]),r["observation_date"],
                     json.dumps(["name","intake_date","health_status","vaccinated","dewormed"])))
            if db.execute("PRAGMA foreign_key_check").fetchall():raise ValueError("Foreign key violation")
            db.commit()
        except Exception:
            db.rollback();raise
        finally:db.close()
        # Atomic no-clobber publication (same directory/filesystem).
        os.link(tmp,destination)
    finally:
        Path(tmp).unlink(missing_ok=True)
    return {"created":True,"count":80,"manifest_sha256":digest}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest",type=Path,required=True)
    p.add_argument("--db",type=Path,required=True)
    p.add_argument("--intake-reference",type=date.fromisoformat,required=True)
    p.add_argument("--apply",action="store_true")
    args=p.parse_args()
    if not args.apply:
        m=json.loads(args.manifest.read_text());print(json.dumps({"dry_run":True,"count":len(m["records"]),"destination":str(args.db)}));return
    print(json.dumps(import_demo(args.manifest,args.db,args.intake_reference)))

if __name__=="__main__":main()
