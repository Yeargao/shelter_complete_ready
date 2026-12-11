"""Local-only temporary V8 showcase launcher; reuse the existing safe preboot."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RELEASE_SHA = '1b77c51c8740c09f6560a2ec674b8640ab672fa1f037f7416c5104f28e00ecfa'


def demo_environment(release, workspace, inherited):
    release = Path(release).resolve(strict=True)
    if not release.is_file() or hashlib.sha256(release.read_bytes()).hexdigest() != RELEASE_SHA:
        raise ValueError('Historical release SHA256 mismatch')
    workspace = Path(workspace).resolve(strict=True)
    if not workspace.is_dir() or any(workspace.iterdir()):
        raise ValueError('A new empty private demo directory is required')
    env = dict(inherited)
    env.update(SHELTER_DB_PATH=str(workspace / 'adoption-only-demo-v8.sqlite3'),
               SHELTER_UPLOAD_DIR=str(workspace / 'uploads'),
               SHELTER_OFFLINE_ANALYSIS_RELEASE=str(release),
               ADOPTION_ONLY_MODE='1', ADOPTION_SHOWCASE_ISOLATED_ACK='1',
               ADOPTION_EXPERIMENTAL_ENABLED='1', ADOPTION_SHOWCASE_ENABLED='1',
               SHELTER_V8_DEMO_ENRICH='1', SHELTER_BIFOR_ENABLED='0',
               SHELTER_CLIP_ENABLED='0', SHELTER_LOW_MEMORY_MODE='0',
               SHELTER_OFFLINE_ADOPTION_RESEARCH='0', LLM_ENABLED='0',
               LLM_DATA_APPROVED='0', GEMINI_API_KEY='', GOOGLE_API_KEY='',
               SHELTER_REQUIRE_OBJECT_STORAGE='0', SHELTER_PHOTO_BUCKET='',
               SHELTER_AUTH_PASSWORDS='', SHELTER_AUTH_SECRET='')
    return env


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release', type=Path, help='Previously supplied derived-only SQLite')
    args = parser.parse_args()
    # A unique workspace avoids changing any existing or production database.
    workspace = Path(tempfile.mkdtemp(prefix='shelter-temporary-demo-'))
    env = demo_environment(args.release, workspace, os.environ)
    print(f'Local demo database: {env["SHELTER_DB_PATH"]}', flush=True)
    return subprocess.call([sys.executable, '-m', 'uvicorn', 'main:app',
                            '--app-dir', 'backend', '--host', '127.0.0.1',
                            '--port', '8001', '--workers', '1'], cwd=ROOT, env=env)


if __name__ == '__main__':
    raise SystemExit(main())
