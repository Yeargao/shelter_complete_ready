"""Summarize existing server timing logs without exporting private payloads.
Gate waits are aggregate, not attributable to individual routes. Native elapsed
is worker execution, not queue time. Reject incomplete production-like traces.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re

ADMITTED = re.compile(r'\bresource_admitted priority=(\d+) wait_ms=(\d+) waiters=(\d+)')
FULL = re.compile(r'\bresource_queue_full priority=(\d+) waiters=(\d+)')
EVICTED = re.compile(r'\bmodel_evicted kind=(\w+) worker_pid=\d+ peak_working_mib=([\d.]+) batches=.*? elapsed_ms=(\d+)')
REQUIRED = {'schedule', 'clip', 'clip_text', 'translate'}


def summarize(log):
    waits = defaultdict(list)
    full = defaultdict(int)
    workers = defaultdict(list)
    for line in log.splitlines():
        if match := ADMITTED.search(line):
            priority, wait, _ = map(int, match.groups())
            waits[str(priority)].append(wait)
        if match := FULL.search(line):
            full[match[1]] += 1
        if match := EVICTED.search(line):
            kind, peak, elapsed = match.groups()
            workers[kind].append({'peak_working_mib': float(peak), 'elapsed_ms': int(elapsed)})
    if not REQUIRED <= workers.keys():
        raise ValueError('Required native workers not observed')
    if 'adoption' in workers or 'bifor' in workers:
        raise ValueError('Unexpected model worker in offline acceptance')
    if not any(wait > 0 for values in waits.values() for wait in values):
        raise ValueError('No positive server gate wait observed')
    return {'server_gate_wait_ms_by_priority': dict(waits),
            'server_queue_full_by_priority': dict(full),
            'native_worker_execution': dict(workers),
            'native_queue_wait_ms': None,
            'scope': 'aggregate gate wait; worker execution excludes pre-spawn admission; no route correlation or native queue wait inferred'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = summarize(args.log.read_text(encoding='utf-8', errors='strict'))
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
