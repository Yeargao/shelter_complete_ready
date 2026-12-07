"""Exchange appearance descriptions for an isolated, initialized Austin-alias demo."""
import argparse
import csv
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adoption_only_runtime import is_path, validate_db


def export(db, directory):
    directory.mkdir()
    photos = directory / 'photos'
    photos.mkdir()
    animals = [dict(row) for row in db.execute('''SELECT a.id AS animal_id,a.name,a.species,
        a.description,a.photo_url,s.source_json FROM animals a
        LEFT JOIN bifor_showcase_source s ON a.id=s.animal_id ORDER BY a.id''')]
    for animal in animals:
        raw_source = animal.pop('source_json')
        if raw_source:
            provenance = json.loads(raw_source)
            fields = ('dataset','dataset_version','license','license_url','attribution','source_id','source_url')
            animal['photo_source'] = {key:provenance[key] for key in fields if key in provenance}
        rows = db.execute('''SELECT id,content,sha256 FROM bifor_showcase_photos
            WHERE animal_id=? ORDER BY id''', (animal['animal_id'],))
        paths = []
        for photo in rows:
            content = photo['content']
            suffix = '.jpg' if content.startswith(b'\xff\xd8') else '.png' if content.startswith(b'\x89PNG') else ''
            path = photos / f"{animal['animal_id']}-{photo['id']}{suffix}"
            path.write_bytes(content)
            paths.append({'path':path.relative_to(directory).as_posix(), 'sha256':photo['sha256']})
        animal['photos'] = paths
        if paths or not animal['photo_url']:
            animal.pop('photo_url')
    (directory / 'animals.json').write_text(json.dumps(animals, ensure_ascii=False, indent=2)+'\n',
                                             encoding='utf-8')
    return len(animals)


def read_descriptions(path):
    with path.open(encoding='utf-8-sig', newline='') as source:
        if path.suffix.lower()=='.json':
            records = json.load(source)
        elif path.suffix.lower()=='.csv':
            reader = csv.DictReader(source, strict=True)
            headers = reader.fieldnames or []
            if len(headers)!=len(set(headers)) or not {'animal_id','description'}<=set(headers):
                raise ValueError('CSV requires unique animal_id and description columns')
            records = list(reader)
        else:
            raise ValueError('Expected .json or .csv')
    if not isinstance(records,list) or not records:
        raise ValueError('Expected at least one description record')
    result = {}
    for row in records:
        if not isinstance(row,dict) or None in row:
            raise ValueError('Invalid record')
        raw = row.get('animal_id')
        if isinstance(raw,str) and raw.isascii() and raw.isdecimal():
            raw = int(raw)
        if type(raw) is not int or not 0<raw<2**63 or raw in result:
            raise ValueError(f'Invalid or duplicate animal ID: {raw}')
        description = row.get('description')
        if not isinstance(description,str) or not description.strip() or len(description)>1000 or '\0' in description:
            raise ValueError(f'Missing or invalid description for animal {raw}')
        result[raw] = (row.get('name'),description.strip())
    return result


def apply_descriptions(db, records):
    """Apply validated records within the caller's existing write transaction."""
    if not db.in_transaction:
        raise ValueError('Description updates require an active transaction')
    animals = {r['id']:r for r in db.execute('SELECT id,name,description FROM animals')}
    updates = []
    for aid,(name,description) in records.items():
        animal = animals.get(aid)
        if animal is None or (name is not None and name!=animal['name']):
            raise ValueError(f'Unknown animal ID or name mismatch: {aid}')
        if animal['description'] == description:
            continue
        if animal['description']:
            raise ValueError(f'Existing edited description for animal {aid}; use the animal editor')
        updates.append((description,aid))
    db.executemany('UPDATE animals SET description=? WHERE id=?',updates)
    return len(updates)


def import_descriptions(db, records):
    with db:
        db.execute('BEGIN IMMEDIATE')
        return apply_descriptions(db, records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['export','import'])
    parser.add_argument('database', type=Path)
    parser.add_argument('path', type=Path)
    args = parser.parse_args()
    try:
        if args.database.is_symlink() or not is_path(args.database.resolve()):
            raise ValueError('Expected an independent adoption-only-demo-*.sqlite3 file')
        db_path = validate_db(args.database)
        mode = 'ro' if args.operation=='export' else 'rw'
        with closing(sqlite3.connect(db_path.as_uri()+'?mode='+mode,uri=True)) as db:
            db.row_factory = sqlite3.Row
            if not db.execute("SELECT 1 FROM sqlite_master WHERE name='v7_demo_aliases'").fetchone():
                raise ValueError('Expected an initialized, enriched demo database')
            if 'description' not in {r['name'] for r in db.execute('PRAGMA table_info(animals)')}:
                raise ValueError('Initialize the demo database with the application first')
            count = (export(db,args.path) if args.operation=='export'
                     else import_descriptions(db,read_descriptions(args.path)))
        print(f'{args.operation}: {count} animals')
    except (ValueError, OSError, sqlite3.Error, csv.Error) as error:
        parser.exit(1,f'{error}\n')


if __name__=='__main__':
    main()
