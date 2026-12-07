"""One-shot model worker. No DB connection or network; caller owns transactions."""
import ctypes
import gc
import json
from pathlib import Path
import sys

from low_memory_runtime import (MIB, MemoryUnavailable, choose_batch, memory_sample,
                                manifest, file_hash, MAX_CROP_PIXELS)

def release():
    gc.collect()
    try:ctypes.CDLL(None).malloc_trim(0)
    except (AttributeError,OSError):pass

def preprocess(crop):
    import numpy as np
    from PIL import Image
    from bifor_inference import VerifiedCrop,decode_crop
    with Image.open(crop) as im:
        if im.width*im.height>MAX_CROP_PIXELS:raise ValueError('Image exceeds budget')
    im=decode_crop(VerifiedCrop(Path(crop).read_bytes(),1))
    x=np.asarray(im.resize((224,224),Image.Resampling.BILINEAR),dtype=np.float32)/np.float32(255)
    x=(x-np.asarray([.485,.456,.406],dtype=np.float32))/np.asarray([.229,.224,.225],dtype=np.float32)
    return x.transpose(2,0,1)

def bifor_vectors(directory,manifest_sha,checkpoint_sha,paths):
    import numpy as np
    import onnxruntime as ort
    from bifor_inference import DIMENSION,PREPROCESS
    from bifor_retrieval import EmbeddingSpec,normalize
    doc=manifest(directory,manifest_sha,checkpoint_sha)
    root=Path(directory).resolve()
    segments=[]
    for s in doc['segments']:
        p=root/s['name']
        if p.stat().st_size!=s['bytes'] or file_hash(p)!=s['sha256']:
            raise ValueError('Segment digest mismatch')
        segments.append(p)
    spec=EmbeddingSpec('bifor-f2:'+checkpoint_sha,PREPROCESS,DIMENSION)
    batches=[];result=[];offset=0
    while offset<len(paths):
        n=choose_batch(len(paths)-offset,3,memory_sample(),96*MIB,24*MIB)
        x=np.stack([preprocess(p) for p in paths[offset:offset+n]])
        xf=np.ascontiguousarray(x[:,:,:,::-1])
        for p in segments:
            # Only one bounded FP32 subgraph resident. Disable arena,
            # memory-pattern retention and weight prepacking.
            if memory_sample().limit-memory_sample().used<48*MIB+2*p.stat().st_size:
                raise MemoryUnavailable('Insufficient segment headroom')
            opts=ort.SessionOptions()
            opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
            opts.enable_cpu_mem_arena=False;opts.enable_mem_pattern=False
            opts.graph_optimization_level=ort.GraphOptimizationLevel.ORT_DISABLE_ALL
            opts.add_session_config_entry('session.disable_prepacking','1')
            session=ort.InferenceSession(str(p),sess_options=opts,providers=['CPUExecutionProvider'])
            x=session.run(['output'],{'input':x})[0]
            xf=session.run(['output'],{'input':xf})[0]
            del session,opts;release()
        features=(x+xf).reshape(n,DIMENSION)
        result.extend([normalize(v,spec) for v in features])
        del x,xf,features;release()
        batches.append(n);offset+=n
    return result,batches

def clip_vectors(weights,paths):
    from clip_onnx import ClipOnnx
    model=ClipOnnx(weights)
    result=[];batches=[];offset=0
    while offset<len(paths):
        # Scheduling groups may shrink, but native graph always sees one image.
        n=choose_batch(len(paths)-offset,4,memory_sample(),16*MIB,24*MIB)
        result.extend(model.embed([p.read_bytes() for p in paths[offset:offset+n]]))
        batches.append(n);offset+=n
    return result,batches

def adoption_values(archive,digest,profiles):
    from adoption_speed import AdoptionSpeedPredictor
    model=AdoptionSpeedPredictor(archive,digest)
    model.model.set_param({'nthread':1})
    result=[];batches=[];offset=0
    while offset<len(profiles):
        n=choose_batch(len(profiles)-offset,32,memory_sample(),12*MIB,64*1024)
        result.extend(model.predict(profiles[offset:offset+n]))
        batches.append(n);offset+=n
    return result,batches

def main():
    kind=sys.argv[1];root=Path(sys.argv[2])
    req=json.loads((root/'request.json').read_text())
    if kind=='bifor':
        n=req['crop_count']
        if type(n) is not int or not 1<=n<=3:raise ValueError('Invalid crop count')
        values,batches=bifor_vectors(req['directory'],req['manifest_sha'],req['checkpoint_sha'],
                                    [root/f'crop-{i}.img' for i in range(n)])
    elif kind=='clip':
        n=req['crop_count']
        if type(n) is not int or not 1<=n<=4:raise ValueError('Invalid CLIP image count')
        values,batches=clip_vectors(req['weights'],[root/f'crop-{i}.img' for i in range(n)])
    elif kind=='translate':
        from clip_translate import translate
        values=[translate(req['assets'],req['query'])];batches=[1]
    elif kind=='clip_text':
        from clip_text import text_vector
        values=[text_vector(req['assets'],req['query'])];batches=[1]
    elif kind=='schedule':
        from resource_solver_core import solve
        from resource_solver_transport import execute
        values=[execute(req,solve)];batches=[1]
    elif kind=='adoption':
        if not 1<=len(req['profiles'])<=1000:raise ValueError('Invalid profile count')
        values,batches=adoption_values(req['archive'],req['digest'],req['profiles'])
    else:raise ValueError('Unknown model')
    (root/'result.json').write_text(json.dumps({'values':values,'batches':batches},allow_nan=False))

if __name__=='__main__':
    try:main()
    except Exception as exc:
        # No sensitive input or traceback in the shared request log.
        (Path(sys.argv[2])/'result.json').write_text(json.dumps({'error':type(exc).__name__}))
        raise SystemExit(1)
