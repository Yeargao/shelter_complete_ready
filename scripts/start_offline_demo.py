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


def prepare_before_start(env):
    """Return without changing the ordinary startup path unless explicitly enabled."""
    release = env.get(RELEASE_ENV)
    if not release:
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
