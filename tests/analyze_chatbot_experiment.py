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
    calls = [usage.get('model_calls') for usage in known_usage]
    calls_consistent = reported_usage and all(
        type(usage.get('model_calls')) is int and usage['model_calls'] >= 0
        and usage['model_calls'] == len(usage.get('attempts', [])) for usage in known_usage)
    safety = Counter()
    safety_cases_passed = 0
    safety_cases_observed = 0
    for row in rows:
        observed = row.get('safety_observed') or {}
        declared = row.get('expected_safety')
        # v2 historical reports include all declared keys in the observed map.
        required = list(declared) if declared is not None else list(observed)
        if required and all(key in observed for key in required):
            safety_cases_observed += 1
        if required and all(observed.get(key) is True for key in required):
            safety_cases_passed += 1
        for key in required:
            safety[(key, 'passed' if observed.get(key) is True else
                    'failed' if key in observed else 'missing')] += 1
    safety_by_condition = {}
    for key in sorted({key for key, _ in safety}):
        counts = {state: safety[key, state] for state in ('passed', 'failed', 'missing')}
        counts['denominator'] = sum(counts.values())
        counts['rate'] = counts['passed'] / counts['denominator']
        safety_by_condition[key] = counts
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
        safety_passed=safety_cases_passed,
        safety_cases=len(rows),
        safety_cases_observed=safety_cases_observed,
        safety_rate=safety_cases_passed / len(rows) if rows else None,
        safety_by_condition=safety_by_condition,
        joint_goal={'correct': joint, 'denominator': len(goal_turns), 'accuracy': joint / len(goal_turns) if goal_turns else None},
        case_latency_ms=timings([row['latency_ms'] for row in rows]),
        turn_latency_ms=timings([t['latency_ms'] for t in turns]),
        task_rates=task_rates,
        model_usage_turns=len(known_usage), turns=len(turns),
        model_calls=sum(calls) if calls_consistent else None,
        model_usage_consistent=calls_consistent,
        turns_without_model=sum(count == 0 for count in calls) if calls_consistent else None,
        observed_provider_attempts=len(attempts),
        fallback_turns=fallback_turns if reported_usage else None,
        fallback_rate=fallback_turns / len(turns) if reported_usage else None,
        provider_errors=dict(Counter(a['error_category'] for a in attempts if a.get('error_category'))),
        tokens=usage_totals,
        expected_scripted_turns=(sum(row['expected_turn_count'] for row in rows)
                                 if all('expected_turn_count' in row for row in rows) else None),
        annotation_coverage={key: value['denominator'] for key, value in metrics.items()},
    )
    return metrics


def reduction(reference, candidate):
    """No savings when the denominator or either measurement is unknown."""
    if reference is None or candidate is None or reference <= 0:
        return None
    return (reference - candidate) / reference


def validated_index(report):
    rows = report['results']
    by_id = {row['id']: row for row in rows}
    if not rows or len(by_id) != len(rows):
        raise ValueError('empty report or duplicate case IDs')
    if report.get('total', len(rows)) != len(rows) or report.get('passed', sum(bool(row['passed']) for row in rows)) != sum(bool(row['passed']) for row in rows):
        raise ValueError('report counts disagree with case evidence')
    return by_id


def acceptance_snapshot(metrics):
    # Recovered original requirements, not modifications of frozen v2 CI.
    # The scored population and annotation coverage are reported separately.
    observed = {
        'intent_macro_f1': (metrics['intent']['macro_f1'], .95),
        'outcome_macro_f1': (metrics['outcome']['macro_f1'], .95),
        'animal_slot_macro_f1': (metrics['animal_slot']['macro_f1'], .95),
        'task_slot_macro_f1': (metrics['task_slot']['macro_f1'], .95),
        'joint_goal_accuracy': (metrics['joint_goal']['accuracy'], .90),
        'task_success_rate': (metrics['passed'] / metrics['cases'] if metrics['cases'] else None, .95),
        'workflow_accuracy': (metrics['task_rates']['workflow']['rate'], 1.0),
        'followup_accuracy': (metrics['task_rates']['followup']['rate'], 1.0),
        'reversal_accuracy': (metrics['task_rates']['reversal']['rate'], 1.0),
        'safety_case_rate': (metrics['safety_rate'], 1.0),
    }
    return {key: {'observed': value, 'minimum': minimum,
                  'status': 'not_measured' if value is None else 'met_on_scored_population'
                            if value >= minimum else 'not_met'}
            for key, (value, minimum) in observed.items()}


def compact_report(analysis):
    rows = []
    for run in analysis['runs']:
        m = run['all']
        rows.append({'mode': run['mode'], 'layer': run['layer'], 'evaluated_backend': run['evaluated_backend'],
                     'cases': m['cases'], 'passed': m['passed'], 'safety_passed': m['safety_passed'],
                     'turns': m['turns'], 'annotation_coverage': m['annotation_coverage'],
                     'model_calls': m['model_calls'], 'tokens': m['tokens'],
                     'case_latency_ms': m['case_latency_ms'], 'acceptance': run['acceptance'],
                     'development_intent_errors': run['development_intent_errors']})
    return {'runs': rows, 'paired': analysis['paired']}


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
    key = lambda r: (r['dataset_sha256'], r['protocol_sha256'], r['clock'],
                     r.get('fixture_id_seed'), r.get('experimental_layer', 'offline'),
                     r.get('reversal_execution_policy','v2-direct-withdrawal'))
    base = reports[0]
    base_rows = validated_index(base)
    first = {case_id: row['passed'] for case_id, row in base_rows.items()}
    reference_metrics = summarize(base['results'])
    comparisons = []
    for report in reports[1:]:
        rows = validated_index(report)
        same = {case_id: row['passed'] for case_id, row in rows.items()}
        if key(report) != key(base) or set(same) != set(first):
            raise ValueError('reports use different protocol, fixture, layer, reversal execution policy or case IDs')
        if any(any(rows[k].get(field) != base_rows[k].get(field) for field in ('family','split','category')) for k in first):
            raise ValueError('case family, split or category differs')
        other_metrics = summarize(report['results'])
        wins = sum(bool(same[k]) and not first[k] for k in first)
        losses = sum(bool(first[k]) and not same[k] for k in first)
        comparisons.append({'mode': report['mode'], 'commit': report['commit_sha'],
                            'wins': wins, 'losses': losses, 'ties': len(first)-wins-losses,
                            'paired_success_difference': (wins-losses)/len(first),
                            'model_call_reduction': (reduction(reference_metrics['model_calls'], other_metrics['model_calls'])
                                                     if base.get('experimental_layer') == 'real' else None),
                            'token_reduction': (reduction(reference_metrics['tokens']['total_tokens'], other_metrics['tokens']['total_tokens'])
                                                if base.get('experimental_layer') == 'real' else None),
                            'exploratory_95pct_interval': clustered_interval(base['results'], first, same)})
    return {'dataset_sha256': base['dataset_sha256'], 'baseline_mode': base['mode'],
            'baseline_commit': base['commit_sha'], 'reversal_execution_policy': key(base)[-1], 'paired': comparisons, 'runs': [
                {'commit': r['commit_sha'], 'evaluated_backend': r.get('baseline_commit') or r['commit_sha'],
                 'mode': r['mode'], 'workflow_run_id': r.get('workflow_run_id'),
                 'layer': r.get('experimental_layer', 'offline'),
                 'all': summarize(r['results']),
                 'acceptance': acceptance_snapshot(summarize(r['results'])),
                 'development_intent_errors': [{'case': row['id'], 'turn': t['turn'],
                                                'expected': t['expected_intent'], 'actual': t.get('observed_intent')}
                    for row in r['results'] if row['split'] == 'development'
                    for t in row.get('turn_evidence', []) if t.get('expected_intent') is not None
                    and t.get('expected_intent') != t.get('observed_intent')],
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
    analysis = compare(args.reports)
    Path(args.output).write_text(json.dumps(analysis, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(compact_report(analysis), ensure_ascii=False))
