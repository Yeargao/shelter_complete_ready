"""Local-only V8 demo: optional pinned native models, then opt-in Gemini."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RELEASE_SHA = '1b77c51c8740c09f6560a2ec674b8640ab672fa1f037f7416c5104f28e00ecfa'
DB_NAME = 'adoption-only-demo-v8.sqlite3'
MARKER = '.shelter-local-demo'
MARKER_VALUE = 'shelter-temporary-demo-v1'


def marker_value(native):
    return MARKER_VALUE + ('-native\n' if native else '-offline\n')


def demo_environment(release, workspace, inherited, *, clip_assets=None,
                     memory_limit_mib=2048, solver_reserve_mib=None, resume=False,
                     enable_llm=False, free_tier_verified=False):
    release = Path(release).resolve(strict=True)
    if not release.is_file() or hashlib.sha256(release.read_bytes()).hexdigest() != RELEASE_SHA:
        raise ValueError('Historical release SHA256 mismatch')
    workspace = Path(workspace).resolve(strict=True)
    if not workspace.is_dir():
        raise ValueError('A private demo directory is required')
    destination = workspace / DB_NAME
    if resume:
        marker = workspace / MARKER
        if (not workspace.name.startswith('shelter-temporary-demo-') or marker.is_symlink()
                or not marker.is_file() or marker.read_text() != marker_value(clip_assets is not None)
                or not destination.is_file() or destination.is_symlink()):
            raise ValueError('Resume requires a previously launched isolated demo database')
    elif any(workspace.iterdir()):
        raise ValueError('A new empty private demo directory is required')
    if solver_reserve_mib is not None and clip_assets is None:
        raise ValueError('Supervised solver requires native mode')
    if clip_assets is not None:
        clip_assets = Path(clip_assets).resolve(strict=True)
        if not clip_assets.is_dir():
            raise ValueError('Prepared CLIP/OPUS-MT asset directory required')
        if not 128 <= memory_limit_mib <= 16384:
            raise ValueError('Invalid native memory limit')
        if solver_reserve_mib is not None and not (1 <= solver_reserve_mib <= 4096 and solver_reserve_mib < memory_limit_mib - 48):
            raise ValueError('Use a measured solver reserve with sufficient headroom')
    env = dict(inherited)
    env.update(SHELTER_DB_PATH=str(destination), SHELTER_UPLOAD_DIR=str(workspace / 'uploads'),
               SHELTER_OFFLINE_ANALYSIS_RELEASE=str(release),
               ADOPTION_ONLY_MODE='1', ADOPTION_SHOWCASE_ISOLATED_ACK='1',
               ADOPTION_EXPERIMENTAL_ENABLED='1', ADOPTION_SHOWCASE_ENABLED='1',
               SHELTER_V8_DEMO_ENRICH='1', SHELTER_BIFOR_ENABLED='0',
               SHELTER_CLIP_ENABLED='1' if clip_assets else '0',
               SHELTER_CLIP_ASSETS_DIR=str(clip_assets) if clip_assets else '',
               SHELTER_LOW_MEMORY_MODE='1' if clip_assets else '0',
               SHELTER_MEMORY_LIMIT_MIB=str(memory_limit_mib),
               SHELTER_SOLVER_WORKER_ENABLED='1' if solver_reserve_mib is not None else '0',
               SHELTER_SOLVER_RESERVE_MIB=str(solver_reserve_mib or ''),
               SHELTER_FOREGROUND_OVERLAP_ENABLED='0',
               SHELTER_FOREGROUND_CARE_OVERLAP_ENABLED='0',
               SHELTER_OFFLINE_ADOPTION_RESEARCH='0', LLM_ENABLED='0',
               LLM_DATA_APPROVED='0', GEMINI_API_KEY='', GOOGLE_API_KEY='',
               SHELTER_REQUIRE_OBJECT_STORAGE='0', SHELTER_PHOTO_BUCKET='',
               SHELTER_AUTH_PASSWORDS='', SHELTER_AUTH_SECRET='')
    if enable_llm:
        # Reuse the same SQLite quota ledger instead of resetting it on each launch.
        # This confirmation is for an independently verified free-tier project,
        # not a provider billing check or an authorization to change billing.
        if not (resume and clip_assets and free_tier_verified):
            raise ValueError('Enable LLM only after the native demo on the same DB and free-tier verification')
        if inherited.get('LLM_DATA_APPROVED') != '1' or not inherited.get('GEMINI_API_KEY', '').strip():
            raise ValueError('Existing Gemini key and approved demo data required')
        env.update(LLM_ENABLED='1', LLM_DATA_APPROVED='1',
                   GEMINI_API_KEY=inherited['GEMINI_API_KEY'])
    return env


def preflight(env):
    if env['SHELTER_CLIP_ENABLED'] == '1' and not sys.platform.startswith('linux'):
        raise ValueError('Native CLIP/OPUS-MT worker requires Linux or WSL2')
    # Existing solver test runs real CP-SAT without a business DB or an API call.
    subprocess.run([sys.executable, 'tests/resource_solver_native_acceptance.py'],
                   cwd=ROOT, env={**env, 'LLM_ENABLED': '0', 'GEMINI_API_KEY': ''}, check=True)
    if env['SHELTER_CLIP_ENABLED'] == '1':
        # verify() checks the already-built assets, including the pinned model,
        # translator, source seed and gallery. It does not download anything.
        script = ('import sys; from pathlib import Path; '
                  'sys.path.insert(0, "backend"); '
                  'from clip_release import verify; '
                  'from low_memory_runtime import memory_sample; '
                  'from importlib.util import find_spec; '
                  'assert all(find_spec(n) for n in ("onnxruntime", "ctranslate2", "tokenizers", "sentencepiece", "opencc")), "Native dependencies missing"; '
                  'verify(Path(sys.argv[1])); m=memory_sample(); '
                  'print("Native memory headroom MiB:", (m.limit-m.used)//1048576); '
                  'assert m.limit-m.used >= 288*1048576, "Insufficient native worker headroom"')
        subprocess.run([sys.executable, '-c', script, env['SHELTER_CLIP_ASSETS_DIR']],
                       cwd=ROOT, env={**env, 'LLM_ENABLED': '0', 'GEMINI_API_KEY': ''}, check=True)
    if env['LLM_ENABLED'] == '1':
        # No network: reuse the application's actual configuration/budget gate.
        script = ('import sys; sys.path.insert(0, "backend"); '
                  'from llm_service import settings_error; '
                  'error=settings_error(); sys.exit(error or 0)')
        subprocess.run([sys.executable, '-c', script], cwd=ROOT, env=env, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release', type=Path, help='Previously supplied derived-only SQLite')
    parser.add_argument('--clip-assets', type=Path, help='Existing verified CLIP/OPUS-MT release directory')
    parser.add_argument('--port', type=int, default=8001, help='Loopback API port')
    parser.add_argument('--memory-limit-mib', type=int, default=2048)
    parser.add_argument('--solver-reserve-mib', type=int, help='Optional measured worker reserve; default uses direct CP-SAT')
    parser.add_argument('--resume-workspace', type=Path, help='Previously launched private demo directory')
    parser.add_argument('--enable-llm', action='store_true', help='Final local activation after native smoke')
    parser.add_argument('--free-tier-verified', action='store_true', help='Existing provider free tier independently checked')
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error('--port must be between 1024 and 65535')
    workspace = args.resume_workspace or Path(tempfile.mkdtemp(prefix='shelter-temporary-demo-'))
    env = demo_environment(args.release, workspace, os.environ, clip_assets=args.clip_assets,
                           memory_limit_mib=args.memory_limit_mib,
                           solver_reserve_mib=args.solver_reserve_mib, resume=bool(args.resume_workspace),
                           enable_llm=args.enable_llm, free_tier_verified=args.free_tier_verified)
    preflight(env)
    if not args.resume_workspace:
        (workspace / MARKER).write_text(marker_value(bool(args.clip_assets)))
    print(f'Local demo database: {env["SHELTER_DB_PATH"]}', flush=True)
    print('Gemini enabled' if env['LLM_ENABLED'] == '1' else 'Gemini disabled', flush=True)
    return subprocess.call([sys.executable, '-m', 'uvicorn', 'main:app',
                            '--app-dir', 'backend', '--host', '127.0.0.1',
                            '--port', str(args.port), '--workers', '1'], cwd=ROOT, env=env)


if __name__ == '__main__':
    raise SystemExit(main())
