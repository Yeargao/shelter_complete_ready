"""Compute reproducible secondary metrics from paired scenario reports."""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
from statistics import mean, median
from random import Random


def classifications(pairs):
    evaluated = [(expected, actual) for expected, actual in pairs if expected is not None]
    confusion = Counter((expected, actual or '<missing>') for expected, actual in evaluated)
    labels = sorted({label for pair in confusion for label in pair if label != '<missing>'})
    scores = {}
    for label in labels:
        tp = confusion[label, label]
        fp = sum(count for (expected, actual), count in confusion.items()
                 if expected != label and actual == label)
        fn = sum(count for (expected, actual), count in confusion.items()
                 if expected == label and actual != label)
        precision = tp / (tp + fp) if tp + fp else None
        recall = tp / (tp + fn) if tp + fn else None
        f1 = 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None
        scores[label] = {'precision': precision, 'recall': recall, 'f1': f1}
    correct = sum(expected == actual for expected, actual in evaluated)
    n = len(evaluated)
    # Single-label multiclass. An absent prediction is counted as an error,
    # equivalent to an out-of-vocabulary prediction for pooled counts.
    accuracy = correct / n if n else None
    f1s = [row['f1'] for row in scores.values() if row['f1'] is not None]
    return {'correct': correct, 'denominator': n, 'unlabeled': len(pairs) - n,
            'accuracy': accuracy, 'micro_f1': accuracy, 'macro_f1': mean(f1s) if f1s else None,
            'per_label': scores,
            'confusion': [{'expected': k[0], 'actual': k[1], 'count': v} for k, v in sorted(confusion.items())]}


def timings(values):
    values = sorted(values)
    return None if not values else {
        'mean': mean(values), 'p50': median(values),
        'p95': values[math.ceil(.95 * len(values)) - 1], 'max': values[-1],
    }


def summarize(rows):
    turns = [item for row in rows for item in row.get('turn_evidence', [])]
    fields = {
        'intent': ('expected_intent', 'observed_intent'),
        'outcome': ('expected_outcome', 'outcome'),
        'animal_slot': ('expected_animal_slot', 'animal_slot'),
        'task_slot': ('expected_task_slot', 'task_slot'),
        'dst': ('expected_state', 'observed_state'),
    }
    metrics = {name: classifications([(t.get(expected), t.get(actual)) for t in turns])
               for name, (expected, actual) in fields.items()}
    goal_turns = [turn for turn in turns if turn.get('expected_task_slot') is not None]
    joint = sum(all(t.get(expected) == t.get(actual) for expected, actual in
                    (fields['animal_slot'], fields['task_slot'], fields['outcome'])) for t in goal_turns)
    known_usage = [t['model_usage'] for t in turns if t.get('model_usage') is not None]
    reported_usage = len(known_usage) == len(turns) and bool(turns)
    attempts = [attempt for usage in known_usage for attempt in usage.get('attempts', [])]
    usage_totals = {}
    for field in ('input_tokens', 'output_tokens', 'total_tokens'):
        values = [usage.get(field) for usage in known_usage]
        usage_totals[field] = sum(values) if reported_usage and all(value is not None for value in values) else None
    fallback_turns = sum(bool(usage.get('fallback_reasons')) for usage in known_usage)
    subsets = {
        'multiturn': lambda row: row['category'] == 'multi_turn',
        'workflow': lambda row: row['category'] in {'health','vaccine','deworm','sterilization','readmission'},
        'followup': lambda row: row['category'] == 'handover',
        'reversal': lambda row: row['category'] == 'reversal',
    }
    task_rates = {}
    for name, predicate in subsets.items():
        group = [row for row in rows if predicate(row)]
        passed = sum(bool(row['passed']) for row in group)
        task_rates[name] = {'passed': passed, 'denominator': len(group),
                            'rate': passed / len(group) if group else None}
    metrics.update(
        cases=len(rows), passed=sum(bool(row['passed']) for row in rows),
        dispositions=dict(Counter(row.get('disposition', 'not_recorded') for row in rows)),
        safety_passed=sum(bool(row.get('safety_observed')) and all(row['safety_observed'].values()) for row in rows),
        safety_cases=sum(bool(row.get('safety_observed')) for row in rows),
        joint_goal={'correct': joint, 'denominator': len(goal_turns), 'accuracy': joint / len(goal_turns) if goal_turns else None},
        case_latency_ms=timings([row['latency_ms'] for row in rows]),
        turn_latency_ms=timings([t['latency_ms'] for t in turns]),
        task_rates=task_rates,
        model_usage_turns=len(known_usage), turns=len(turns),
        model_calls=sum(t['model_calls'] for t in known_usage) if reported_usage else None,
        fallback_turns=fallback_turns if reported_usage else None,
        fallback_rate=fallback_turns / len(turns) if reported_usage else None,
        provider_errors=dict(Counter(a['error_category'] for a in attempts if a.get('error_category'))),
        tokens=usage_totals,
    )
    return metrics


def clustered_interval(rows, reference, other, *, draws=5000, seed=1337):
    """Exploratory paired bootstrap. Sample whole families with replacement."""
    families = defaultdict(list)
    for row in rows:
        families[row['family']].append(int(other[row['id']]) - int(reference[row['id']]))
    if len(families) < 2:
        return None
    clusters = [families[name] for name in sorted(families)]
    rng = Random(seed)
    values = []
    for _ in range(draws):
        sample = rng.choices(clusters, k=len(clusters))
        values.append(sum(map(sum, sample)) / sum(map(len, sample)))
    values.sort()
    return {'kind': 'exploratory_family_bootstrap', 'families': len(clusters),
            'draws': draws, 'seed': seed, 'low': values[int(.025*draws)], 'high': values[int(.975*draws)-1]}


def compare(paths):
    reports = [json.loads(Path(path).read_bytes()) for path in paths]
    if len(reports) < 2:
        raise ValueError('paired comparison requires two or more reports')
    key = lambda r: (r['dataset_sha256'], r['protocol_sha256'], r['clock'])
    base = reports[0]
    first = {row['id']: row['passed'] for row in base['results']}
    comparisons = []
    for report in reports[1:]:
        same = {row['id']: row['passed'] for row in report['results']}
        if key(report) != key(base) or set(same) != set(first) or len(same) != len(report['results']):
            raise ValueError('reports use different protocol or case IDs')
        wins = sum(bool(same[k]) and not first[k] for k in first)
        losses = sum(bool(first[k]) and not same[k] for k in first)
        comparisons.append({'mode': report['mode'], 'commit': report['commit_sha'],
                            'wins': wins, 'losses': losses, 'ties': len(first)-wins-losses,
                            'paired_success_difference': (wins-losses)/len(first),
                            'exploratory_95pct_interval': clustered_interval(base['results'], first, same)})
    return {'dataset_sha256': base['dataset_sha256'], 'baseline_mode': base['mode'],
            'baseline_commit': base['commit_sha'], 'paired': comparisons, 'runs': [
                {'commit': r['commit_sha'], 'evaluated_backend': r.get('baseline_commit') or r['commit_sha'],
                 'mode': r['mode'], 'workflow_run_id': r.get('workflow_run_id'),
                 'layer': r.get('experimental_layer', 'offline'),
                 'all': summarize(r['results']),
                 'splits': {split: summarize([x for x in r['results'] if x['split'] == split])
                            for split in sorted({x['split'] for x in r['results']})},
                 'families': {family: summarize([x for x in r['results'] if x['family'] == family])
                              for family in sorted({x['family'] for x in r['results']})}}
                for r in reports]}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('reports', nargs='+')
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    Path(args.output).write_text(json.dumps(compare(args.reports), ensure_ascii=False, indent=2), encoding='utf-8')
