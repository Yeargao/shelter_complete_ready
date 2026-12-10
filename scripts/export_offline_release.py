"""Export only verified synthetic adoption rows for a separate release import.

Never exports the live roster, photos, clinical records, accounts or worker state.
The resulting SQLite is an input to offline_analysis.py merge, not a runtime DB.
"""
import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3

from offline_analysis import SCHEMA, TABLE, readonly, validate_analysis

MODEL_SHA = 'd0ef93fc38ecef719fc5303ba53b752a5adae8d608ac4bdbe067e6e0e6dd3c49'
SYNTHETIC_RULE = 'bifor-synthetic-showcase-v1'


def file_sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def export(source, output, expected_sha):
    source = Path(source).resolve(strict=True)
    output = Path(output).resolve()
    if output.exists() or source == output:
        raise FileExistsError('Release output must be new')
    if file_sha(source) != expected_sha:
        raise ValueError('Source digest mismatch')
    with closing(readonly(source)) as src:
        src.execute('BEGIN')
        validate_analysis(src)
        marker = src.execute('SELECT schema FROM bifor_showcase_marker').fetchall()
        if marker != [(SYNTHETIC_RULE,)]:
            raise ValueError('Not the isolated synthetic showcase')
        ids = src.execute('SELECT id FROM animals WHERE is_active=1 ORDER BY id').fetchall()
        source_ids = src.execute('SELECT animal_id FROM bifor_showcase_source WHERE synthetic_rule=? ORDER BY animal_id', (SYNTHETIC_RULE,)).fetchall()
        if len(ids) != 80 or ids != source_ids or src.execute('SELECT COUNT(*) FROM animals').fetchone()[0] != 80:
            raise ValueError('Unexpected synthetic roster')
        if src.execute('SELECT 1 FROM bifor_showcase_photos WHERE staff_provenance_json IS NOT NULL').fetchone():
            raise ValueError('Non-source photos present')
        rows = src.execute(f'SELECT * FROM {TABLE} ORDER BY animal_id').fetchall()
        columns = [r[1] for r in src.execute(f'PRAGMA table_info({TABLE})')]
        if len(rows) != 80 or [(r[0],) for r in rows] != ids:
            raise ValueError('Incomplete analysis coverage')
        status, model, reason = (columns.index(k) for k in ('status', 'model_sha256', 'reason'))
        if any(r[status] != 'analyzed' or r[model] != MODEL_SHA or r[reason] is not None for r in rows):
            raise ValueError('Unexpected analysis status or model')
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open('xb'):
            pass
        try:
            with closing(sqlite3.connect(output)) as dst, dst:
                dst.execute('PRAGMA foreign_keys=ON')
                dst.execute('CREATE TABLE animals(id INTEGER PRIMARY KEY)')
                dst.execute(SCHEMA)
                if columns != [r[1] for r in dst.execute(f'PRAGMA table_info({TABLE})')]:
                    raise ValueError('Analysis schema mismatch')
                dst.executemany('INSERT INTO animals VALUES (?)', ids)
                dst.executemany(f'INSERT INTO {TABLE} VALUES ({",".join("?" for _ in columns)})', rows)
                validate_analysis(dst)
                if dst.execute(f'SELECT * FROM {TABLE} ORDER BY animal_id').fetchall() != rows:
                    raise ValueError('Release rows differ from source')
            if file_sha(source) != expected_sha:
                raise ValueError('Source changed during export')
        except BaseException:
            output.unlink(missing_ok=True)
            raise
    return {'schema':'offline-adoption-release-v1', 'scope':SYNTHETIC_RULE,
            'source_sha256':expected_sha, 'release_sha256':file_sha(output), 'rows':len(rows),
            'runtime_db':False, 'model_sha256':MODEL_SHA}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source'); p.add_argument('output'); p.add_argument('--source-sha256', required=True)
    a=p.parse_args()
    print(json.dumps(export(a.source,a.output,a.source_sha256),sort_keys=True))


if __name__=='__main__':
    main()
