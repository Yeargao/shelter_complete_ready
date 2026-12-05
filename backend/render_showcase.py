"""Explicit opt-in hosted academic demo activation, before main opens any DB."""
import json
import os
from pathlib import Path
import shutil
import tempfile
from contextlib import closing
import sqlite3

from provision_render_showcase import OUTPUT,SEED_NAME,CHECKPOINT_SHA,verify_assets
from bifor_inference import DIMENSION,PREPROCESS
from bifor_retrieval import EmbeddingSpec
from bifor_showcase_index import load_index

def check_auth(env):
    # Never expose the historical 01/02 local demonstration credentials online.
    try:
        passwords=json.loads(env.get('SHELTER_AUTH_PASSWORDS',''))
        secret=env.get('SHELTER_AUTH_SECRET','')
        if (not isinstance(passwords,dict) or '1' not in passwords or len(secret)<32
                or secret=='local-demo-change-me'
                or any(k not in {'1','2','3','4','5','6'} or not isinstance(v,str) or len(v)<12 for k,v in passwords.items())
                or len(set(passwords.values()))!=len(passwords)):
            raise ValueError()
    except (ValueError,TypeError):
        raise RuntimeError('Hosted showcase requires strong distinct account passwords and auth secret') from None

def activate(env=os.environ,asset_root=OUTPUT,runtime_root=None):
    if env.get('SHELTER_RENDER_SHOWCASE')!='1':return False
    if env.get('SHELTER_MODEL_DEPLOYMENT_ACK')!='1':
        raise RuntimeError('Hosted model research-use authorization required')
    check_auth(env)
    if env.get('SHELTER_DB_PATH'):
        raise RuntimeError('Automatic showcase activation refuses an externally configured DB path')
    asset_root=Path(asset_root).resolve()
    receipt=verify_assets(asset_root)
    # An independent disposable runtime copy. Preserve it on same-instance
    # process restarts; no overwrite, no original shelter DB fallback.
    parent=Path(runtime_root or tempfile.gettempdir()).resolve()
    folder=parent/('shelter-showcase-'+receipt['seed_sha256'][:24])
    folder.mkdir(mode=0o700,parents=True,exist_ok=True)
    if folder.is_symlink():raise RuntimeError('Invalid showcase directory')
    db=folder/'bifor-demo-showcase-render.sqlite3'
    if not db.exists():
        with tempfile.NamedTemporaryFile(dir=folder,delete=False) as f:
            tmp=Path(f.name)
        try:
            shutil.copyfile(asset_root/SEED_NAME,tmp)
            try:os.link(tmp,db)
            except FileExistsError:pass
        finally:tmp.unlink(missing_ok=True)
    if db.is_symlink():raise RuntimeError('Invalid showcase DB')
    with closing(sqlite3.connect(db.as_uri()+'?mode=ro',uri=True)) as c:
        c.row_factory=sqlite3.Row
        load_index(c,EmbeddingSpec('bifor-f2:'+CHECKPOINT_SHA,PREPROCESS,DIMENSION))
    env.update({
        'SHELTER_DB_PATH':str(db),
        'SHELTER_UPLOAD_DIR':str(folder/'uploads'),
        'SHELTER_BIFOR_ENABLED':'1','SHELTER_BIFOR_ISOLATED_ACK':'1','SHELTER_BIFOR_SYNTHETIC_ACK':'1',
        'ADOPTION_EXPERIMENTAL_ENABLED':'1','ADOPTION_SHOWCASE_ENABLED':'1','ADOPTION_SHOWCASE_ISOLATED_ACK':'1',
        'SHELTER_LOW_MEMORY_MODE':'1','SHELTER_MEMORY_LIMIT_MIB':'512',
        'SHELTER_BIFOR_CHECKPOINT_SHA256':CHECKPOINT_SHA,
        'SHELTER_BIFOR_ONNX_DIR':str(asset_root/'segments'),
        'SHELTER_BIFOR_ONNX_MANIFEST_SHA256':receipt['manifest_sha256'],
        'WEB_CONCURRENCY':'1','OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1',
        'NUMEXPR_NUM_THREADS':'1',
        # Synthetic data and resource acceptance do not authorize paid LLM calls.
        'LLM_ENABLED':'0',
    })
    print('Hosted academic showcase activated: verified isolated seed and FP32 segments; temporary data; LLM disabled',flush=True)
    return True
