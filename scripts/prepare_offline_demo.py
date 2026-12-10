"""Build a NEW isolated demo DB from a pinned seed and derived-only release.

Run before application boot, outside the live database. No prediction, download,
configuration change, or update of an existing database is performed.
"""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

from export_offline_release import MODEL_SHA, SYNTHETIC_RULE, file_sha
from offline_analysis import SCHEMA, TABLE, merge, readonly, validate_analysis


def enrich_verified_v8(stage, source, source_sha, expected):
    """Enrich a second fresh copy only after the original release passed strict merge."""
    import sqlite3
    from adoption_only_runtime import enrich_fresh_demo, validate_db
    from offline_adoption import saved

    enriched = stage.with_name('enriched.sqlite3')
    shutil.copyfile(source, enriched)
    if file_sha(enriched) != source_sha:
        raise ValueError('Pinned enrichment seed digest mismatch')
    enrich_fresh_demo(enriched, v8=True)
    with closing(sqlite3.connect(enriched)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('BEGIN IMMEDIATE')
        db.execute(SCHEMA)
        columns = [r[1] for r in db.execute(f'PRAGMA table_info({TABLE})')]
        db.executemany(f'INSERT INTO {TABLE} VALUES ({",".join("?" for _ in columns)})', expected)
        rows = db.execute('SELECT * FROM animals WHERE is_active=1 ORDER BY id').fetchall()
        if len(rows) != len(expected) or [r['id'] for r in rows] != [r[0] for r in expected]:
            raise ValueError('Enriched roster differs from verified release')
        if db.execute('SELECT COUNT(*) FROM animals').fetchone()[0] != len(expected):
            raise ValueError('Unexpected additional animal in enriched seed')
        counts = {'analyzed': 0, 'stale': 0}
        for animal in rows:
            result = saved(db, animal)
            if result['status'] not in counts or result.get('score') is None:
                raise ValueError('Enrichment changed a verified analysis identity')
            counts[result['status']] += 1
        db.row_factory = None
        validate_analysis(db)
        if db.execute(f'SELECT * FROM {TABLE} ORDER BY animal_id').fetchall() != expected:
            raise ValueError('Enriched analysis differs from verified release')
    validate_db(enriched)
    return enriched, counts



def prepare(source, release, output, *, source_sha, release_sha, enrich_v8=False):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
    from adoption_only_runtime import BASE_TABLES, is_path, validate_db

    source, release = Path(source).resolve(strict=True), Path(release).resolve(strict=True)
    output = Path(output)
    if output.exists() or output.is_symlink() or not is_path(output):
        raise ValueError('A new independent adoption-only demo path is required')
    output = output.resolve()
    if source.samefile(release) or output in (source, release):
        raise ValueError('Seed, release and destination must be separate files')
    if file_sha(source) != source_sha or file_sha(release) != release_sha:
        raise ValueError('Pinned seed or release digest mismatch')
    # Only static, pinned artifacts qualify; a WAL/journal is not covered by the
    # supplied SHA. Validate and merge copies, never open the input databases.
    def reject_sidecars():
        if any(Path(str(p)+suffix).exists() for p in (source, release)
               for suffix in ('-wal', '-shm', '-journal')):
            raise ValueError('Pinned input must not have SQLite sidecars')
    reject_sidecars()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.offline-demo-', dir=output.parent) as directory:
        stage = Path(directory) / 'stage.sqlite3'
        release_copy = Path(directory) / 'release.sqlite3'
        shutil.copyfile(source, stage)
        shutil.copyfile(release, release_copy)
        if file_sha(stage) != source_sha or file_sha(release_copy) != release_sha:
            raise ValueError('Pinned input copy digest mismatch')
        for path in (stage, release_copy):
            with closing(readonly(path)) as db:
                if db.execute('PRAGMA journal_mode').fetchone()[0] == 'wal':
                    raise ValueError('Pinned input must not use WAL mode')
        with closing(readonly(stage)) as db:
            tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            indexed = tables == BASE_TABLES | {'clip_photo_embeddings', 'clip_intake_checks'}
            if not indexed and tables != BASE_TABLES:
                raise ValueError('Refuse initialized or non-source-only database')
            if indexed and (db.execute('SELECT COUNT(*) FROM clip_intake_checks').fetchone()[0]
                            or db.execute('SELECT COUNT(*) FROM clip_photo_embeddings').fetchone()[0] != 240
                            or db.execute("SELECT 1 FROM clip_photo_embeddings WHERE source != 'showcase' OR source IS NULL").fetchone()):
                raise ValueError('Not a fresh source-only CLIP index')
            ids = db.execute('SELECT id FROM animals WHERE is_active=1 ORDER BY id').fetchall()
            source_ids = db.execute('SELECT animal_id FROM bifor_showcase_source WHERE synthetic_rule=? ORDER BY animal_id', (SYNTHETIC_RULE,)).fetchall()
            if (len(ids) != 80 or ids != source_ids or db.execute('SELECT COUNT(*) FROM animals').fetchone()[0] != 80
                    or db.execute('SELECT COUNT(*) FROM bifor_showcase_photos').fetchone()[0] != 240
                    or db.execute('SELECT 1 FROM bifor_showcase_photos WHERE staff_provenance_json IS NOT NULL').fetchone()):
                raise ValueError('Unexpected synthetic roster or photo provenance')
        validate_db(stage, seed=not indexed)
        with closing(readonly(release_copy)) as db:
            validate_analysis(db)
            if ({r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")} != {'animals', TABLE}
                    or [r[1] for r in db.execute('PRAGMA table_info(animals)')] != ['id']
                    or db.execute('SELECT id FROM animals ORDER BY id').fetchall() != ids):
                raise ValueError('Not a derived-only matching release')
            expected = db.execute(f'SELECT * FROM {TABLE} ORDER BY animal_id').fetchall()
            if (len(expected) != 80 or db.execute(f"SELECT COUNT(*) FROM {TABLE} WHERE status='analyzed' AND model_sha256=? AND reason IS NULL", (MODEL_SHA,)).fetchone()[0] != 80):
                raise ValueError('Incomplete or unexpected release analysis')
        merge(release_copy, stage)
        validate_db(stage)
        with closing(readonly(stage)) as db:
            validate_analysis(db)
            if db.execute(f'SELECT * FROM {TABLE} ORDER BY animal_id').fetchall() != expected:
                raise ValueError('Prepared analysis differs from pinned release')
        statuses = {'analyzed': len(expected), 'stale': 0}
        if enrich_v8:
            stage, statuses = enrich_verified_v8(stage, source, source_sha, expected)
        reject_sidecars()
        if file_sha(source) != source_sha or file_sha(release) != release_sha:
            raise ValueError('Seed or release changed during preparation')
        prepared_sha = file_sha(stage)
        stage.chmod(0o600)
        # Atomic publication: even a concurrent creator is never overwritten.
        os.link(stage, output)
    return {'schema': 'offline-demo-preparation-v1', 'source_sha256': source_sha,
            'release_sha256': release_sha, 'prepared_sha256': prepared_sha,
            'rows': len(expected), 'clip_indexed': indexed, 'v8_enriched': enrich_v8,
            'analysis_status_counts': statuses, 'production_db_updated': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('release')
    parser.add_argument('output')
    parser.add_argument('--source-sha256', required=True)
    parser.add_argument('--release-sha256', required=True)
    parser.add_argument('--enrich-v8', action='store_true', help='Apply audited V8 enrichment to a new verified demo copy')
    args = parser.parse_args()
    print(json.dumps(prepare(args.source, args.release, args.output,
                             source_sha=args.source_sha256, release_sha=args.release_sha256,
                             enrich_v8=args.enrich_v8), sort_keys=True))


if __name__ == '__main__':
    main()
