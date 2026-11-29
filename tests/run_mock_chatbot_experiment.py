"""Run the frozen workflow matrix with a simulated, abstaining Gemini transport."""
import argparse
from contextlib import contextmanager
import os
from unittest.mock import patch

from run_hybrid_scenarios import main as scenarios


def simulated_provider(instruction, content, schema, maximum, model=None):
    name = schema.get('x_function_name')
    if name == 'query_shelter':
        args = {'intent': 'unknown', 'period': 'all_day', 'sort': 'none', 'count_only': False}
    elif name == 'classify_care_outcome':
        args = {'intent': 'UNCERTAIN', 'selections': [], 'needs_clarification': True}
    elif name == 'interpret_shelter_request':
        args = {'intent': 'UNCERTAIN', 'function': 'abstain', 'candidate': None,
                'current_outcome_uncertain': True, 'missing_slots': [],
                'uncertain_slots': ['current_outcome'], 'time_roles': []}
    elif name == 'interpret_query_time':
        args = {'intent':'UNCERTAIN','function':'abstain','query_intent':'unknown',
                'period':'all_day','sort':'none','count_only':False,'time_roles':[],
                'missing_slots':[]}
    else:
        raise AssertionError('Unexpected model function in full Mock experiment')
    return {'modelVersion': 'mock-abstention-v1',
            'candidates': [{'finishReason': 'STOP', 'content': {'parts': [
                {'functionCall': {'name': name, 'args': args}},
            ]}}]}


@contextmanager
def provider(mode):
    import llm_service

    with patch.object(llm_service, 'gemini_call', simulated_provider), patch.dict(os.environ, {
        'GEMINI_API_KEY': 'test-transport-stub',
        'LLM_ENABLED': '0' if mode == 'rule_based' else '1',
        'LLM_DATA_APPROVED': '1',
    }):
        yield


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=('rule_based','llm_first','hybrid'), required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    raise SystemExit(scenarios(['--mode', args.mode, '--output', args.output],
                               provider=provider, experimental_layer='mock'))
