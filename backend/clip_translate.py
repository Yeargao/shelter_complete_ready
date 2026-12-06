"""Pinned offline zh->en OPUS-MT translation, isolated from the web process.
Original Helsinki-NLP / OPUS-MT (CC BY 4.0); converted by Second Dawn to
CTranslate2 INT8, not retrained. No external inference or query logging.
Input script normalization: opencc-python-reimplemented 0.1.7 (Apache License),
https://pypi.org/project/opencc-python-reimplemented/0.1.7/ ; OpenCC dictionaries.
This is a separately versioned preprocessing candidate, not new model weights.
"""
import json
from pathlib import Path
import re
import shutil
import subprocess
import unicodedata
import zipfile
from clip_onnx import digest_file

REPO="Second-Dawn-Lab/owll-language-packs"
REV="d024a4c5340ae7a4d73d28482579b43afc0fc238"
PACK="opus-mt-zh-en-ct2-int8.zip"
SHA="1b8522dc3dc578654b58c661d5b6ae249c7c36200b863e1d64859ef8565050fd"
VERSION="opus-mt-zh-en-ct2-int8:"+SHA
FILES={"model.bin","config.json","shared_vocabulary.json","source.spm","target.spm","manifest.json"}

def prepare(root):
    root=Path(root); dest=root/"translation";dest.mkdir()
    archive=root/PACK
    subprocess.run(["curl","--fail","--location","--proto","=https","--connect-timeout","15","--max-time","180","--max-filesize","104857600","--output",str(archive),f"https://huggingface.co/{REPO}/resolve/{REV}/{PACK}"],check=True)
    if digest_file(archive)!=SHA:raise ValueError("Translation archive hash mismatch")
    # Extract only required data, never trust archive paths or executable members.
    with zipfile.ZipFile(archive) as z:
        seen=set()
        for entry in z.infolist():
            name=Path(entry.filename).name
            if entry.is_dir() or name not in FILES:continue
            if name in seen or not 0<entry.file_size<=128*1024*1024:raise ValueError("Invalid translation archive member")
            with z.open(entry) as source,(dest/name).open("xb") as target:shutil.copyfileobj(source,target,1024*1024)
            seen.add(name)
        if seen!=FILES:raise ValueError("Incomplete translation archive")
    (dest/"verified.json").write_text(json.dumps({"version":VERSION,"files":{name:digest_file(dest/name) for name in sorted(FILES)}},sort_keys=True))
    archive.unlink()
    verify(root)

def verify(root):
    directory=Path(root)/"translation"
    manifest=json.loads((directory/"verified.json").read_text())
    if manifest.get("version")!=VERSION or set(manifest.get("files",{}))!=FILES:raise ValueError("Translation manifest mismatch")
    for name,sha in manifest["files"].items():
        path=directory/name
        if not path.is_file() or not 0<path.stat().st_size<=128*1024*1024 or digest_file(path)!=sha:raise ValueError("Translation asset mismatch")
    return directory

def needs_translation(query):
    return bool(re.search(r"[\u3400-\u9fff\U00020000-\U0002fa1f]",query))

MAX_CHINESE_QUERY_CHARS=25

def validate_chinese_query(query):
    # Count Unicode code points after normalization, including punctuation and
    # Latin letters in mixed-language input; spaces do not consume the budget.
    q=unicodedata.normalize("NFKC",query)
    if needs_translation(q) and sum(not c.isspace() for c in q)>MAX_CHINESE_QUERY_CHARS:
        raise ValueError("中文或中英混合描述最多25字（不含空白）")
    return q

TRANSLATION_PREPROCESS_VERSION="opencc-t2s-0.1.7-v1"

def translation_source(query):
    # Apply the original budget BEFORE conversion; do not drop any attributes.
    query=validate_chinese_query(query)
    from opencc import OpenCC
    converted=OpenCC('t2s').convert(query)
    return validate_chinese_query(converted)

def translate(root,query):
    query=translation_source(query)
    import ctranslate2
    import sentencepiece as spm
    directory=verify(root)
    src=spm.SentencePieceProcessor(model_file=str(directory/"source.spm"))
    tgt=spm.SentencePieceProcessor(model_file=str(directory/"target.spm"))
    tokens=src.encode(query,out_type=str)
    if not tokens or len(tokens)>192:raise ValueError("Translation input exceeds token limit")
    model=ctranslate2.Translator(str(directory),device="cpu",compute_type="int8",inter_threads=1,intra_threads=1)
    # Marian source sequences terminate with EOS; SentencePiece alone does not add it.
    # Use bounded beam search and prevent repeated trigrams rather than truncating
    # the translated description to fit CLIP. The downstream token gate remains.
    result=model.translate_batch([tokens+["</s>"]],beam_size=4,max_input_length=193,max_decoding_length=128,no_repeat_ngram_size=3,return_end_token=True)
    out=result[0].hypotheses[0]
    if not out or out[-1]!="</s>":raise ValueError("Translation truncated")
    text=unicodedata.normalize("NFKC",tgt.decode(out[:-1])).strip()
    if not text or needs_translation(text) or not re.search(r"[A-Za-z]",text) or "<unk>" in text:raise ValueError("Translation did not produce usable English")
    # No CLIP native model is loaded here; only the verified tokenizer.
    # The full translation must have terminated successfully before filtering.
    del model
    from clip_text import fit_translated_prompt
    return fit_translated_prompt(root,text)
