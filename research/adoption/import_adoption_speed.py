"""Create an isolated SQLite research DB; never overwrite or modify an existing DB."""
import argparse,json,os,sqlite3,sys,tempfile
from datetime import date
from pathlib import Path
from contextlib import closing
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'backend'))
from adoption_speed import SOURCE,SCHEMA,project,sha

def import_demo(manifest,destination,intake_date):
    manifest=Path(manifest);destination=Path(destination).resolve();digest=sha(manifest)
    if destination.suffix!='.sqlite3' or not destination.name.startswith('adoption-speed-demo-') or destination==Path(os.getenv('SHELTER_DB_PATH','/nonexistent')).resolve():raise ValueError('Unsafe destination')
    m=json.loads(manifest.read_text());rows=m['records']
    if m['source']!=SOURCE or m['schema']!=SCHEMA or len(rows)!=80 or len({r['source_id'] for r in rows})!=80:raise ValueError('Invalid demo manifest')
    if destination.exists():
        with closing(sqlite3.connect(destination.as_uri()+'?mode=ro',uri=True)) as db:
            if db.execute('SELECT manifest_sha256,intake_reference FROM adoption_speed_import').fetchone()==(digest,intake_date.isoformat()) and db.execute('SELECT COUNT(*) FROM adoption_speed_profiles').fetchone()[0]==80:return False
        raise FileExistsError('Refuse to overwrite existing DB')
    destination.parent.mkdir(parents=True,exist_ok=True);fd,tmp=tempfile.mkstemp(dir=destination.parent);os.close(fd)
    try:
        db=sqlite3.connect(tmp)
        try:
            db.execute('PRAGMA foreign_keys=ON');db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE animals (id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,species TEXT NOT NULL,breed TEXT,age_months INTEGER,sex TEXT,health_status TEXT,vaccinated TEXT,sterilized TEXT,dewormed TEXT,intake_date TEXT,photo_url TEXT,is_active INTEGER NOT NULL DEFAULT 1)')
            db.execute('CREATE TABLE adoption_speed_profiles (animal_id INTEGER PRIMARY KEY REFERENCES animals(id),source_id TEXT UNIQUE NOT NULL,features_json TEXT NOT NULL,projection_json TEXT NOT NULL)')
            db.execute('CREATE TABLE adoption_speed_import (manifest_sha256 TEXT PRIMARY KEY,intake_reference TEXT NOT NULL)')
            db.execute('INSERT INTO adoption_speed_import VALUES (?,?)',(digest,intake_date.isoformat()))
            for i,r in enumerate(rows,1):
                f=r['features'];v=r['projection']
                if v!=project(f,v['breed']):raise ValueError('Projection mismatch')
                fields=list(v);cur=db.execute('INSERT INTO animals (name,intake_date,'+','.join(fields)+') VALUES ('+','.join('?' for _ in range(len(fields)+2))+')',(f'研究展示{i:03}',intake_date.isoformat(),*(v[k] for k in fields)))
                db.execute('INSERT INTO adoption_speed_profiles VALUES (?,?,?,?)',(cur.lastrowid,r['source_id'],json.dumps(f),json.dumps(v)))
            if db.execute('PRAGMA foreign_key_check').fetchall():raise ValueError('Foreign key violation')
            db.commit()
        except Exception:db.rollback();raise
        finally:db.close()
        os.link(tmp,destination)
    finally:Path(tmp).unlink(missing_ok=True)
    return True
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--manifest',required=True,type=Path);p.add_argument('--db',required=True,type=Path);p.add_argument('--intake-reference',required=True,type=date.fromisoformat);p.add_argument('--apply',action='store_true');a=p.parse_args()
    if a.apply:print({'created':import_demo(a.manifest,a.db,a.intake_reference),'count':80})
    else:print({'dry_run':True,'count':len(json.loads(a.manifest.read_text())['records'])})
