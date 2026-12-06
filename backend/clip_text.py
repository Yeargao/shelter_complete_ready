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

MAX_PROMPT_CHARS=512
MAX_TRANSLATION_CHARS=4096

def _english_description(query,max_chars):
    q=" ".join(unicodedata.normalize("NFKC",query).split())
    if not q or len(q)>max_chars or not re.search(r"[A-Za-z]",q):
        raise ValueError("請輸入有效英文外觀描述")
    from clip_translate import needs_translation
    if needs_translation(q):raise ValueError("中文需完成翻譯")
    return q

def prompt(query):
    return _english_description(query,MAX_PROMPT_CHARS)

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

MAX_TEXT_TOKENS=77

def verified_tokenizer(root):
    from tokenizers import Tokenizer
    _,path=verify_assets(root)
    tok=Tokenizer.from_file(str(path))
    tok.no_padding();tok.no_truncation()
    return tok

def token_ids(tok,query):
    ids=tok.encode(query,add_special_tokens=True).ids
    if len(ids)<2 or ids[0]!=49406 or ids[-1]!=49407:
        raise TextTokenizerMismatch("CLIP tokenizer mismatch")
    return ids

def compact_translation(query):
    """Remove only request framing and adjacent repeated phrases.
    Preserve order, negation, conjunctions, quantities and distinct attributes.
    Never use a general stop-word list or arbitrary tail truncation.
    """
    q=re.sub(r"^(?:i(?:'m| am) looking for|i (?:would like|want) to (?:find|adopt)|i (?:would like|want)|please (?:find|show me))\s+","",query,flags=re.I)
    words=q.split()
    # Collapse exact adjacent repeats, longest first. Do not remove a phrase
    # with negation/contrast/quantity or punctuation that may alter its meaning.
    protected={"no","not","never","without","except","neither","nor","but","or","and","only","more","less","than"}
    for width in range(min(12,len(words)//2),0,-1):
        i=0
        while i+2*width<=len(words):
            span=words[i:i+width]
            if (span==words[i+width:i+2*width]
                    and all(re.fullmatch(r"[A-Za-z-]+",w) and w.lower() not in protected for w in span)):
                del words[i+width:i+2*width]
            else:i+=1
    return " ".join(words)

def fit_translated_prompt(root,query):
    # Intermediate translator output has its own finite budget. Applying the
    # final prompt length before compaction would reject recoverable repetition.
    q=_english_description(query,MAX_TRANSLATION_CHARS)
    tok=verified_tokenizer(root)
    framed=re.sub(r"^(?:i(?:'m| am) looking for|i (?:would like|want) to (?:find|adopt)|i (?:would like|want)|please (?:find|show me))\s+","",q,flags=re.I)
    q=_english_description(framed,MAX_TRANSLATION_CHARS)
    if len(q)>MAX_PROMPT_CHARS or len(token_ids(tok,q))>MAX_TEXT_TOKENS:
        q=_english_description(compact_translation(q),MAX_TRANSLATION_CHARS)
    if len(q)>MAX_PROMPT_CHARS or len(token_ids(tok,q))>MAX_TEXT_TOKENS:
        raise TextTokenBudgetError("Translation cannot fit CLIP without losing distinct text")
    return prompt(q)

def text_vector(root,query):
    import numpy as np
    import onnxruntime as ort
    model=Path(root)/"text.onnx"
    ids=token_ids(verified_tokenizer(root),query)
    if len(ids)>MAX_TEXT_TOKENS:
        raise TextTokenBudgetError("CLIP token limit")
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
