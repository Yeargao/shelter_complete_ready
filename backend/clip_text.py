"""Matching pinned CLIP text tower, no network or persistent native model."""
import json
from pathlib import Path
import re
import unicodedata
from clip_onnx import SPEC, REVISION, digest_file
from clip_index import normalize

TEXT_SHA256="73baab855d406190da9faa498cfedf65f15cf309f4cc7385b7b032e6d08e5c3a"
TEXT_VERSION="clip-text-int8:"+TEXT_SHA256

# Fixed categories are safe to log through the existing isolated worker.
class TextTokenBudgetError(ValueError):
    pass

class TextTokenizerMismatch(ValueError):
    pass

class TextProjectionError(ValueError):
    pass

class TextEmbeddingError(ValueError):
    pass

def prompt(query):
    q=" ".join(unicodedata.normalize("NFKC",query).split())
    if not q or len(q)>512 or not re.search(r"[A-Za-z]",q):
        raise ValueError("請輸入有效英文外觀描述")
    from clip_translate import needs_translation
    if needs_translation(q):raise ValueError("中文需完成翻譯")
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
    if not 2<=len(ids)<=77:
        raise TextTokenBudgetError("CLIP token limit")
    if ids[0]!=49406 or ids[-1]!=49407:
        raise TextTokenizerMismatch("CLIP tokenizer mismatch")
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
        if size<len(ids):raise TextTokenBudgetError("CLIP text too long")
        padded=ids+[49407]*(size-len(ids))
    else:padded=ids
    feed={"input_ids":np.asarray([padded],dtype=np.int64)}
    if "attention_mask" in inputs:feed["attention_mask"]=np.asarray([[1]*len(ids)+[0]*(len(padded)-len(ids))],dtype=np.int64)
    if "position_ids" in inputs:feed["position_ids"]=np.arange(len(padded),dtype=np.int64).reshape(1,-1)
    result=session.run(["text_embeds"],feed)[0]
    if result.shape!=(1,SPEC.dimension):raise TextProjectionError("Text projection mismatch")
    try:
        return normalize(result[0],SPEC)
    except ValueError as exc:
        raise TextEmbeddingError("Invalid text embedding") from exc
