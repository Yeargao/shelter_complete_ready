"""Actual app with explicit fixture model, private disposable DB only.
No accuracy/official weights are asserted. Run only under test workflow.
"""
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
from bifor_inference import DIMENSION,PREPROCESS
from bifor_retrieval import EmbeddingSpec
import bifor_http
import main
import uvicorn

def run():
    db=Path(os.environ['SHELTER_DB_PATH']).resolve()
    if db.name!='bifor-demo-browser.sqlite3' or os.environ.get('SHELTER_BIFOR_BROWSER_FIXTURE')!='1':
        raise RuntimeError('Disposable browser fixture required')
    model_sha='a'*64
    vector=[1.0]+[0.0]*(DIMENSION-1)
    spec=EmbeddingSpec('bifor-f2:'+model_sha,PREPROCESS,DIMENSION)
    with main.connect() as c:
        dogs=[r[0] for r in c.execute("SELECT id FROM animals WHERE species='dog' ORDER BY id")]
        assert len(dogs)>=2
        c.execute("UPDATE animals SET is_active=0,exit_date='2026-12-05',exit_reason='adoption',intake_date='2026-01-01' WHERE id=?",(dogs[0],))
        c.execute("UPDATE animals SET is_active=1,exit_date=NULL,exit_reason=NULL WHERE id=?",(dogs[1],))
    gallery=db.parent/'browser-gallery.json'
    doc={'schema':'bifor-private-gallery-v1','model_version':spec.model_version,'preprocess_version':PREPROCESS,
         'dimension':DIMENSION,'rows':[{'animal_id':a,'image_id':i,'sha256':hashlib.sha256(str(i).encode()).hexdigest(),
           'source':'synthetic browser fixture','license':'test only','verified_by':1,'vector':vector} for i,a in enumerate(dogs,1)]}
    gallery.write_text(json.dumps(doc))
    os.environ.update(SHELTER_BIFOR_CHECKPOINT='fixture-only',SHELTER_BIFOR_CHECKPOINT_SHA256=model_sha,
        SHELTER_BIFOR_GALLERY=str(gallery),SHELTER_BIFOR_GALLERY_SHA256=hashlib.sha256(gallery.read_bytes()).hexdigest())
    class Fixture:
        def __init__(self):self.spec=spec
        def embed(self,crops):return [vector for _ in crops]
    bifor_http.load_model=lambda *_:Fixture()
    uvicorn.run(main.app,host='127.0.0.1',port=8001)

if __name__=='__main__':run()
