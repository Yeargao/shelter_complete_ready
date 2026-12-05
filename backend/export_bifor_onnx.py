"""Offline lossless FP32 export of the pinned BIFOR checkpoint.
Build-time/offline only; never run inside the constrained serving process or
redistribute generated weights without authorization.
"""
import argparse
import json
from pathlib import Path
from bifor_inference import BiforInference,PREPROCESS,DIMENSION
from low_memory_runtime import MANIFEST_SCHEMA,MAX_SEGMENT,file_hash

def export(checkpoint,sha,destination):
    import torch
    from torch import nn
    destination=Path(destination)
    destination.mkdir(parents=True,exist_ok=False)
    model=BiforInference(checkpoint,sha).model.eval()
    # Stem/downsample and pooling are indivisible; ConvNeXt stages consist
    # of independent residual blocks. Pack adjacent units by FP32 weight size.
    units=[]
    for layer in model.feature_extractor[0]:
        if isinstance(layer,nn.Sequential) and len(layer) and all(type(u).__name__=='CNBlock' for u in layer):
            units.extend(layer)
        else:units.append(layer)
    units.extend(list(model.feature_extractor)[1:])
    groups=[];group=[];size=0
    for unit in units:
        n=sum(p.numel()*p.element_size() for p in unit.parameters())
        if group and size+n>24*1024*1024:
            groups.append(group);group=[];size=0
        group.append(unit);size+=n
    if group:groups.append(group)
    x=torch.zeros((1,3,224,224),dtype=torch.float32)
    docs=[]
    with torch.inference_mode():
        for i,g in enumerate(groups):
            segment=nn.Sequential(*g).eval()
            p=destination/f'part-{i:03d}.onnx'
            torch.onnx.export(segment,(x,),str(p),input_names=['input'],output_names=['output'],
                              dynamic_axes={'input':{0:'batch'},'output':{0:'batch'}},
                              opset_version=17,dynamo=False,external_data=False)
            x=segment(x)
            if p.stat().st_size>MAX_SEGMENT:raise ValueError('Exported segment exceeds bound')
            docs.append({'name':p.name,'bytes':p.stat().st_size,'sha256':file_hash(p)})
    if tuple(x.shape)!=(1,DIMENSION,1,1):raise ValueError('Incorrect output shape')
    doc={'schema':MANIFEST_SCHEMA,'checkpoint_sha256':sha,'preprocess':PREPROCESS,
         'dimension':DIMENSION,'precision':'float32','segments':docs}
    manifest=destination/'manifest.json'
    manifest.write_text(json.dumps(doc,sort_keys=True,separators=(',',':')))
    print(json.dumps({'manifest_sha256':file_hash(manifest),'segments':len(docs),
                      'max_segment_bytes':max(s['bytes'] for s in docs),'checkpoint_sha256':sha}))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--checkpoint',required=True);p.add_argument('--sha256',required=True)
    p.add_argument('--output',required=True);a=p.parse_args()
    export(a.checkpoint,a.sha256,a.output)
