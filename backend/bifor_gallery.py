"""Immutable, operator-approved private gallery for the isolated BIFOR demo.

The pinned manifest is an attestation of provenance, NOT a proof of model
accuracy. It must be independently constructed from verified dog crops.
No photo bytes, paths, or original dataset are published by this loader.
"""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
from bifor_inference import DIMENSION, PREPROCESS
from bifor_retrieval import EmbeddingSpec, DogEmbedding, normalize
from bifor_intake import payload_digest

SHA = re.compile(r'[0-9a-f]{64}')
SCHEMA = 'bifor-private-gallery-v1'
MAX_BYTES = 32 * 1024 * 1024
MAX_ROWS = 5000

@dataclass(frozen=True)
class Gallery:
    digest: str
    spec: EmbeddingSpec
    embeddings: tuple
    photo_hashes: dict

def load_gallery(path, expected_sha, model_sha):
    if not isinstance(expected_sha,str) or not SHA.fullmatch(expected_sha) or not isinstance(model_sha,str) or not SHA.fullmatch(model_sha):
        raise ValueError('Pinned gallery and checkpoint hashes required')
    with Path(path).open('rb') as f:
        raw=f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES or hashlib.sha256(raw).hexdigest()!=expected_sha:
        raise ValueError('Gallery digest or size mismatch')
    doc=json.loads(raw)
    spec=EmbeddingSpec('bifor-f2:'+model_sha,PREPROCESS,DIMENSION)
    if (not isinstance(doc,dict) or set(doc)!={'schema','model_version','preprocess_version','dimension','rows'}
            or doc['schema']!=SCHEMA or doc['model_version']!=spec.model_version
            or doc['preprocess_version']!=spec.preprocess_version or doc['dimension']!=spec.dimension
            or not isinstance(doc['rows'],list) or len(doc['rows'])>MAX_ROWS):
        raise ValueError('Invalid gallery manifest')
    images=set(); hashes=set(); result=[]; photo_hashes={}
    for item in doc['rows']:
        if (not isinstance(item,dict) or set(item)!={'animal_id','image_id','sha256','source','license','verified_by','vector'}
                or any(type(item[k]) is not int or item[k]<=0 for k in ('animal_id','image_id','verified_by'))
                or item['verified_by']!=1
                or not isinstance(item['sha256'],str) or not SHA.fullmatch(item['sha256'])
                or item['image_id'] in images or item['sha256'] in hashes
                or any(not isinstance(item[k],str) or not 1<=len(item[k].strip())<=1000 for k in ('source','license'))
                or not isinstance(item['vector'],list)):
            raise ValueError('Invalid gallery row or duplicate photo')
        images.add(item['image_id']);hashes.add(item['sha256'])
        vector=normalize(item['vector'],spec)
        result.append(DogEmbedding(item['animal_id'],item['image_id'],spec,vector))
        photo_hashes[item['image_id']]=item['sha256']
    return Gallery(expected_sha,spec,tuple(result),photo_hashes)

def snapshot(db,gallery):
    dogs=[dict(r) for r in db.execute("SELECT * FROM animals WHERE species='dog' ORDER BY id")]
    by_id={r['id']:r for r in dogs}
    indexed={r.animal_id for r in gallery.embeddings}
    if indexed!=set(by_id):
        raise ValueError('Gallery incomplete or references a different dog population')
    stays=[dict(r) for r in db.execute("SELECT h.* FROM animal_stay_history h JOIN animals a ON a.id=h.animal_id WHERE a.species='dog' ORDER BY h.id")]
    return payload_digest({'gallery':gallery.digest,'dogs':dogs,'stays':stays}),by_id
