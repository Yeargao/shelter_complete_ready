"""Small, versioned in-process cache for successful offline translations only."""
from collections import OrderedDict
import hashlib
import json
from pathlib import Path
import threading
import time
import logging

LOG=logging.getLogger(__name__)


def key_for(root,query,version,preprocess):
    # Key the actual accepted normalized query, pinned model and tokenizer contracts.
    # Never log or persist the input text. Read only bounded small manifests.
    digests=[]
    for rel in ('translation/verified.json','text_manifest.json'):
        with (Path(root)/rel).open('rb') as f:raw=f.read(65537)
        if not 0<len(raw)<=65536:raise ValueError('Invalid translation manifest size')
        digests.append(hashlib.sha256(raw).hexdigest())
    return hashlib.sha256(json.dumps([str(Path(root).resolve()),version,preprocess,*digests,query],ensure_ascii=False).encode()).hexdigest()


class TranslationCache:
    def __init__(self,*,capacity=64,ttl=600,clock=time.monotonic):
        if capacity<1 or ttl<=0:raise ValueError('Invalid translation cache bounds')
        self.capacity=capacity;self.ttl=ttl;self.clock=clock
        self.entries=OrderedDict();self.lock=threading.Lock()

    def get(self,root,query,version,preprocess,run,verify,prompt):
        # Low-memory runtime already serializes model work. Also coalesce calls
        # if reached directly from multiple threads; a failed run is never cached.
        with self.lock:
            key=key_for(root,query,version,preprocess)
            now=self.clock()
            for k in list(self.entries):
                if self.entries[k][0]<=now:del self.entries[k]
            entry=self.entries.get(key)
            if entry is not None:
                try:
                    # Preserve the existing fail-closed missing/corrupted asset
                    # behavior even when the successful translation was cached.
                    verify(root)
                    if key_for(root,query,version,preprocess)!=key:raise ValueError('Translation assets changed')
                    output=prompt(entry[1])
                except Exception:
                    del self.entries[key];raise
                self.entries.move_to_end(key)
                LOG.info('translation_cache_hit')
                return output
            values=run('translate',{'assets':str(root),'query':query})
            if not isinstance(values,list) or len(values)!=1 or not isinstance(values[0],str):raise ValueError('Incomplete translation')
            output=prompt(values[0])
            if key_for(root,query,version,preprocess)!=key:raise ValueError('Translation assets changed')
            if len(output.encode())>4096:raise ValueError('Translation result exceeds cache bound')
            self.entries[key]=(self.clock()+self.ttl,output)
            while len(self.entries)>self.capacity:self.entries.popitem(last=False)
            LOG.info('translation_cache_miss')
            return output


CACHE=TranslationCache()


def translated_prompt(root,query,run):
    from clip_translate import VERSION,TRANSLATION_PREPROCESS_VERSION,verify as verify_translation,validate_chinese_query
    from clip_text import prompt,verify_assets
    def verify(root):
        verify_translation(root)
        verify_assets(root)
    return CACHE.get(root,validate_chinese_query(query),VERSION,TRANSLATION_PREPROCESS_VERSION,run,verify,prompt)
