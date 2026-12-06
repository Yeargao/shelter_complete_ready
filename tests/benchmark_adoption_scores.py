"""Measure isolated ranking and worker loads, excluding fixture provisioning."""
import json
import math
import resource
import sqlite3
import statistics
import sys
import tempfile
import time
from pathlib import Path
from contextlib import closing
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
import low_memory_runtime
from adoption_only_runtime import provision
from bifor_showcase_seed import ARCHIVE, MODEL_SHA, SyntheticShowcaseAdoptionService
from adoption_priority_policy import QUESTIONS
from low_memory_runtime import EvictingAdoptionPredictor
with tempfile.TemporaryDirectory() as td:
    path=provision(Path(td)/'adoption-only-demo-benchmark.sqlite3')
    elapsed=[]
    loads = []
    worker = low_memory_runtime.run_worker
    def measured(kind, *args):
        loads.append(kind)
        return worker(kind, *args)
    low_memory_runtime.run_worker = measured
    for i in range(12):
        t=time.perf_counter()
        predictor=EvictingAdoptionPredictor(ARCHIVE, MODEL_SHA)
        if '--cache' in sys.argv:
            from adoption_score_cache import CachedAdoptionPredictor
            predictor=CachedAdoptionPredictor(predictor,path)
        with closing(sqlite3.connect(path)) as db:
            db.row_factory=sqlite3.Row
            result=SyntheticShowcaseAdoptionService(predictor).recommendations(db,dict.fromkeys(QUESTIONS,2))
        assert len(result['recommendations'])==80
        elapsed.append(round(time.perf_counter()-t,4))
    print(json.dumps(dict(worker_calls=len(loads), seconds=elapsed,p50=statistics.median(elapsed[1:]),p95=sorted(elapsed[1:])[math.ceil(.95*(len(elapsed)-1))-1],child_maxrss_KiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss, parent_maxrss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)))
