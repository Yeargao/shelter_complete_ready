"""Matching pinned CLIP text tower, no network or persistent native model."""
import json
from pathlib import Path
import re
import unicodedata
from clip_onnx import SPEC, REVISION, digest_file
from clip_index import normalize

TEXT_SHA256="73baab855d406190da9faa498cfedf65f15cf309f4cc7385b7b032e6d08e5c3a"
TEXT_VERSION="clip-text-int8:"+TEXT_SHA256
# Small explicit visual vocabulary, not a general translator. Never guess health,
# personality, actual age, eligibility or other nonvisual clinical facts.
PHRASES={
    "我想找":"","我想要":"","我想領養":"","想找":"","找一隻":"","一隻":"",
    "黑白相間":" black and white ","黑白":" black and white ",
    "黑色":" black ","白色":" white ","棕色":" brown ","咖啡色":" brown ",
    "黃色":" yellow ","金色":" golden ","灰色":" gray ",
    "長毛":" long-haired ","短毛":" short-haired ","捲毛":" curly-haired ",
    "蓬鬆":" fluffy ","垂耳":" floppy ears ","立耳":" upright ears ",
    "尖耳":" pointed ears ","大耳朵":" big ears ","小型":" small ","大型":" large ",
    "斑點":" spotted ","條紋":" striped ","幼犬":" puppy ",
    "狗狗":" dog ","犬隻":" dog ","小狗":" dog ","狗":" dog ","犬":" dog ",
    "貓咪":" cat ","貓":" cat ","動物":" animal ","的":" ","有":" with ",
    "和":" and ","與":" and ","、":" ","，":" ","。":" "," ":" ",
}
def prompt(query):
    q=unicodedata.normalize("NFKC",query).strip()
    if not q or len(q)>180:raise ValueError("請輸入 1–180 字的外觀描述")
    if re.search(r"[\u3400-\u9fff]",q):
        # Longest first; unrecognized fragments are rejected, never silently dropped.
        keys=sorted(PHRASES,key=len,reverse=True)
        for key in keys:q=q.replace(key,PHRASES[key])
        if re.search(r"[\u3400-\u9fff]",q):
            raise ValueError("中文僅支援常見外觀詞；請改用英文描述或下方照護篩選器")
    q=" ".join(q.split())
    if not q or not q.isascii():raise ValueError("請使用英文或支援的中文外觀描述")
    return q

def verify_assets(root):
    root=Path(root)
    meta=json.loads((root/"text_manifest.json").read_text())
    if meta.get("revision")!=REVISION or meta.get("model_sha256")!=TEXT_SHA256:
        raise ValueError("Text asset manifest mismatch")
    model=root/"text.onnx";tokenizer=root/"tokenizer.json"
    if not 0<model.stat().st_size<80*1024*1024 or digest_file(model)!=TEXT_SHA256:
        raise ValueError("CLIP text model mismatch")
    if not 0<tokenizer.stat().st_size<4*1024*1024 or digest_file(tokenizer)!=meta.get("tokenizer_sha256"):
        raise ValueError("CLIP tokenizer mismatch")
    return model,tokenizer

def text_vector(root,query):
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer
    model,tokenizer=verify_assets(root)
    tok=Tokenizer.from_file(str(tokenizer))
    tok.no_padding();tok.no_truncation()
    enc=tok.encode(query,add_special_tokens=True)
    ids=enc.ids
    if not 2<=len(ids)<=77 or ids[0]!=49406 or ids[-1]!=49407:
        raise ValueError("CLIP token limit or tokenizer mismatch")
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=opts.inter_op_num_threads=1
    opts.enable_cpu_mem_arena=False;opts.enable_mem_pattern=False
    opts.add_session_config_entry("session.disable_prepacking","1")
    session=ort.InferenceSession(str(model),sess_options=opts,providers=["CPUExecutionProvider"])
    inputs={v.name:v for v in session.get_inputs()}
    if "input_ids" not in inputs or set(inputs)-{"input_ids","attention_mask","position_ids"}:
        raise ValueError("Unsupported CLIP text inputs")
    # Pad only if the exported graph requires a fixed length.
    size=inputs["input_ids"].shape[-1]
    if isinstance(size,int):
        if size<len(ids):raise ValueError("CLIP text too long")
        padded=ids+[49407]*(size-len(ids))
    else:padded=ids
    feed={"input_ids":np.asarray([padded],dtype=np.int64)}
    if "attention_mask" in inputs:feed["attention_mask"]=np.asarray([[1]*len(ids)+[0]*(len(padded)-len(ids))],dtype=np.int64)
    if "position_ids" in inputs:feed["position_ids"]=np.arange(len(padded),dtype=np.int64).reshape(1,-1)
    result=session.run(["text_embeds"],feed)[0]
    if result.shape!=(1,SPEC.dimension):raise ValueError("Text projection mismatch")
    return normalize(result[0],SPEC)
