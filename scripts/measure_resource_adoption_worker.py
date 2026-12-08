"""Real supervisor and pinned model in constrained Linux container; no DB writes."""
import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import resource
import sqlite3
import sys
import time
from unittest.mock import patch

ROOT = Path('/app/backend')
sys.path.insert(0, str(ROOT))
from adoption_showcase import ARCHIVE, MODEL_SHA, FIELDS, profile
from adoption_only_runtime import SEED
from adoption_worker_env import interpreter
from low_memory_runtime import EvictingAdoptionPredictor, memory_sample

def main(mode):
    assert Path('/sys/fs/cgroup/memory.max').read_text().strip() == str(512*1024*1024)
    assert Path('/sys/fs/cgroup/memory.swap.max').read_text().strip() == '0'
    assert interpreter() != sys.executable
    model = EvictingAdoptionPredictor(ARCHIVE, MODEL_SHA)
    with closing(sqlite3.connect(SEED.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        db.row_factory=sqlite3.Row
        rows=db.execute('SELECT '+','.join('a.'+f for f in FIELDS)+',s.breed_code FROM animals a JOIN bifor_showcase_source s ON a.id=s.animal_id ORDER BY a.id').fetchall()
        assert len(rows)==80
        profiles=[profile(row,{'breed_code':row['breed_code']},model.encoder) for row in rows]
    selected = interpreter() if mode=='lean' else sys.executable
    if mode=='lean':
        assert '.adoption-inference-venv' in selected
    trials=[]
    with patch('adoption_worker_env.interpreter',return_value=selected):
        for _ in range(3):
            before=memory_sample().used
            start=time.monotonic()
            scores=model.predict(profiles)
            elapsed=time.monotonic()-start
            assert len(scores)==80
            trials.append(dict(seconds=elapsed, before_working=before,
                post_working=memory_sample().used,
                child_peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
                kernel_peak_bytes=int(Path('/sys/fs/cgroup/memory.peak').read_text()),
                score_sha=hashlib.sha256(json.dumps(scores,allow_nan=False).encode()).hexdigest()))
    events=dict(line.split() for line in Path('/sys/fs/cgroup/memory.events').read_text().splitlines())
    assert events['oom']==events['oom_kill']=='0'
    assert len({t['score_sha'] for t in trials})==1
    print(json.dumps(dict(mode=mode, trials=trials, events=events)))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['shared','lean'])
    main(p.parse_args().mode)
