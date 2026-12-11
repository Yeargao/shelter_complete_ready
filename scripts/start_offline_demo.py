"""Optionally prepare the pinned V8 historical demo before starting the API.

Only a new isolated database may be prepared. Existing databases are never
reseeded. No download, model inference or production data mutation occurs here.
"""
from contextlib import closing
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
RELEASE_SHA = '1b77c51c8740c09f6560a2ec674b8640ab672fa1f037f7416c5104f28e00ecfa'
RELEASE_ENV = 'SHELTER_OFFLINE_ANALYSIS_RELEASE'
BUNDLED = ROOT / 'backend' / 'adoption_assets' / 'historical_v8_scores.b64'
BUNDLED_RAW_SHA = 'c482d55265b23880739a4eff3bddb155b813e4ed3433a7227c49d6d24c365f7f'
BUNDLED_ROWS_SHA = '413926f139e021c27de54c5cce30bdee6d2b2edf77b4a87d707cc7ee7a8831a6'


def materialize_bundled_release(source, destination):
    """Reconstruct the exact saved synthetic rows, not a model prediction."""
    import base64
    import hashlib
    import json
    import sqlite3
    import struct
    import zlib
    from adoption_showcase import FIELDS, MODEL_SHA
    from adoption_speed import FEATURES, validate_profile
    from offline_adoption import digest, values
    from offline_analysis import SCHEMA, TABLE, dump, readonly, validate_analysis
    record = struct.Struct('<8H10d')
    packed = zlib.decompress(base64.b64decode(BUNDLED.read_bytes().strip(), validate=True))
    if len(packed) != 80 * record.size or hashlib.sha256(packed).hexdigest() != BUNDLED_RAW_SHA:
        raise ValueError('Bundled synthetic analysis digest mismatch')
    rows = []
    with closing(readonly(source)) as db:
        db.row_factory = sqlite3.Row
        animals = db.execute('SELECT ' + ','.join(FIELDS) + ' FROM animals ORDER BY id').fetchall()
        if [a['id'] for a in animals] != list(range(1, 81)):
            raise ValueError('Bundled synthetic roster identity mismatch')
        for animal, unpacked in zip(animals, record.iter_unpack(packed)):
            features = validate_profile(dict(zip(FEATURES, unpacked[:8])))
            margin, base, *contributions = unpacked[8:]
            terms = [dict(feature=k, value=features[k], shap=v) for k, v in zip(FEATURES, contributions)]
            rows.append((animal['id'], 'analyzed', None, float(min(4, max(0, margin))),
                         margin, base, margin, digest(values(db, animal)), digest(dict(animal)),
                         dump(features), digest(features), dump(terms), 'petfinder-xgb-1500db1ccfa5',
                         MODEL_SHA, '2026-12-10T14:56:39.523173+00:00', 'raw_margin'))
    serialized = json.dumps(rows, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()
    if hashlib.sha256(serialized).hexdigest() != BUNDLED_ROWS_SHA:
        raise ValueError('Bundled historical analysis differs from the pinned release')
    with destination.open('xb'):
        pass
    with closing(sqlite3.connect(destination)) as db, db:
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('CREATE TABLE animals(id INTEGER PRIMARY KEY)')
        db.execute(SCHEMA)
        db.executemany('INSERT INTO animals VALUES (?)', [(r[0],) for r in rows])
        db.executemany(f'INSERT INTO {TABLE} VALUES ({",".join("?" for _ in rows[0])})', rows)
        validate_analysis(db)
        if db.execute(f'SELECT * FROM {TABLE} ORDER BY animal_id').fetchall() != rows:
            raise ValueError('Bundled release row mismatch')
    return hashlib.sha256(destination.read_bytes()).hexdigest()


def bundled_demo_requested(env):
    """Only the explicitly isolated V8 showcase gets a bundled first boot."""
    return (env.get('ADOPTION_ONLY_MODE') == '1'
            and env.get('ADOPTION_SHOWCASE_ISOLATED_ACK') == '1'
            and env.get('SHELTER_V8_DEMO_ENRICH') == '1'
            and env.get('SHELTER_BIFOR_ENABLED') != '1'
            and bool(env.get('SHELTER_DB_PATH')))


def prepare_before_start(env):
    """Return without changing the ordinary startup path unless explicitly enabled."""
    release = env.get(RELEASE_ENV)
    bundled = not release and bundled_demo_requested(env)
    if not release and not bundled:
        return
    if (env.get('ADOPTION_ONLY_MODE') != '1'
            or env.get('ADOPTION_SHOWCASE_ISOLATED_ACK') != '1'
            or env.get('SHELTER_V8_DEMO_ENRICH') != '1'
            or env.get('SHELTER_BIFOR_ENABLED') == '1'
            or not env.get('SHELTER_DB_PATH')):
        raise ValueError('Historical release requires the explicitly isolated V8 demo')
    sys.path.insert(0, str(ROOT / 'backend'))
    from adoption_only_runtime import DIGEST, SEED, is_path, validate_db
    from offline_analysis import TABLE, readonly, validate_analysis
    from prepare_offline_demo import prepare

    destination = Path(env['SHELTER_DB_PATH'])
    if destination.is_symlink() or not is_path(destination) or destination.resolve() == SEED.resolve():
        raise ValueError('Historical release requires an independent demo destination')
    if destination.exists():
        # Auto-bundled startup never replaces or reseeds an existing database.
        # Explicit release requests retain the strict restart guard below.
        if bundled:
            return
        validate_db(destination)
        from bifor_showcase_seed import MODEL_SHA, TARGET
        with closing(readonly(destination)) as db:
            db.execute('BEGIN')
            if not db.execute('SELECT 1 FROM sqlite_master WHERE type=\'table\' AND name=?', (TABLE,)).fetchone():
                raise ValueError('Existing demo has no historical analysis; refuse to reseed')
            # The source roster is fixed even when current care, intake or
            # active status changes, or new animals are added. An empty/partial
            # analysis table must not silently start as a historical demo.
            source_ids = db.execute('SELECT animal_id FROM bifor_showcase_source ORDER BY animal_id').fetchall()
            actual = db.execute(f'SELECT animal_id,status,model_sha256,reason FROM {TABLE} ORDER BY animal_id').fetchall()
            expected = [(aid, 'analyzed', MODEL_SHA, None) for (aid,) in source_ids]
            if len(source_ids) != TARGET or actual != expected:
                raise ValueError('Existing demo historical analysis coverage mismatch; refuse to reseed')
            validate_analysis(db)
        return
    if env.get('SHELTER_CLIP_ENABLED') == '1':
        from clip_release import assets_dir, verify
        source, manifest = verify(assets_dir())
        source_sha = manifest['indexed_seed_sha256']
    else:
        source, source_sha = SEED, DIGEST.read_text().strip()
    if bundled:
        import tempfile
        with tempfile.TemporaryDirectory(prefix='shelter-bundled-release-') as directory:
            reconstructed = Path(directory) / 'release.sqlite3'
            reconstructed_sha = materialize_bundled_release(source, reconstructed)
            prepare(source, reconstructed, destination, source_sha=source_sha,
                    release_sha=reconstructed_sha, enrich_v8=True)
    else:
        prepare(source, Path(release), destination, source_sha=source_sha,
                release_sha=RELEASE_SHA, enrich_v8=True)


def main():
    command = sys.argv[1:]
    if not command:
        raise SystemExit('A server command is required')
    prepare_before_start(os.environ)
    os.execvp(command[0], command)


if __name__ == '__main__':
    main()
