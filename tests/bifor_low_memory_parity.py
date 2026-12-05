"""Compare segmented FP32 execution against all 80 original Torch identity probes."""
import argparse
import math
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from bifor_inference import DIMENSION,PREPROCESS
from bifor_retrieval import EmbeddingSpec,retrieve_candidates
from bifor_showcase_index import load_index
from low_memory_runtime import file_hash
from low_memory_worker import bifor_vectors

def main():
    p=argparse.ArgumentParser();p.add_argument('--db',required=True);p.add_argument('--segments',required=True);p.add_argument('--sha256',required=True);a=p.parse_args()
    spec=EmbeddingSpec('bifor-f2:'+a.sha256,PREPROCESS,DIMENSION)
    db=sqlite3.connect(Path(a.db).resolve().as_uri()+'?mode=ro',uri=True);db.row_factory=sqlite3.Row
    gallery=load_index(db,spec)
    assert gallery.digest=='aa0f0a7bce76909b410d5d3d0e290ccede859d92b7845d329829b8b2cc2d682a'
    probes={}
    for item in gallery.embeddings:probes.setdefault(item.animal_id,item)
    assert len(probes)==80
    worst=0.;min_cos=1.;top5=0
    with tempfile.TemporaryDirectory() as td:
        paths=[]
        for item in probes.values():
            path=Path(td)/f'{item.image_id}.jpg'
            path.write_bytes(db.execute('SELECT content FROM bifor_showcase_photos WHERE id=?',(item.image_id,)).fetchone()[0]);paths.append(path)
        values,batches=bifor_vectors(a.segments,file_hash(Path(a.segments)/'manifest.json'),a.sha256,paths)
        assert len(values)==80 and sum(batches)==80
        for old,new in zip(probes.values(),values):
            error=max(abs(x-y) for x,y in zip(old.vector,new));worst=max(worst,error)
            cosine=math.fsum(x*y for x,y in zip(old.vector,new));min_cos=min(min_cos,cosine)
            g=[v for v in gallery.embeddings if v.image_id!=old.image_id]
            original=retrieve_candidates([old.vector],g,spec);candidate=retrieve_candidates([new],g,spec)
            assert [c.animal_id for c in original]==[c.animal_id for c in candidate],f'Top5 changed for {old.animal_id}'
            top5+=1
        assert worst<=2e-5 and min_cos>=.999999
    print(f'FP32 parity: {len(values)} identities, max_abs={worst:.9g}, min_cosine={min_cos:.12f}, identical_top5={top5}, batches={batches}')
    from adoption_showcase import ARCHIVE,MODEL_SHA,profile
    from adoption_speed import AdoptionSpeedPredictor
    from low_memory_worker import adoption_values
    predictor=AdoptionSpeedPredictor(ARCHIVE,MODEL_SHA)
    profiles=[profile(row,{'breed_code':row['breed_code']},predictor.encoder) for row in db.execute('SELECT a.*,s.breed_code FROM animals a JOIN bifor_showcase_source s ON a.id=s.animal_id ORDER BY a.id')]
    expected=predictor.predict(profiles)
    actual,batches=adoption_values(ARCHIVE,MODEL_SHA,profiles)
    assert len(expected)==len(actual)==80 and max(abs(a-b) for a,b in zip(expected,actual))<=1e-7
    print(f'XGBoost parity: 80 profiles, max_abs={max(abs(a-b) for a,b in zip(expected,actual))}, batches={batches}')
if __name__=='__main__':main()
