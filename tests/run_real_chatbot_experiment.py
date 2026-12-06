"""Guarded real-Gemini experiment. Ordinary PR checks never run this entrypoint."""
import argparse
from contextlib import contextmanager
from datetime import date
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

from hybrid_corpus import validate
from research_gemini_budget import AttemptLedger, BudgetDenied, load_allocation, verify_append_only
from run_hybrid_scenarios import main as scenarios, research_turn

MODEL = 'gemini-3.1-flash-lite'
PRICE_URL = 'https://ai.google.dev/gemini-api/docs/pricing#gemini-3.1-flash-lite'
INPUT_NANODOLLARS = 250
OUTPUT_NANODOLLARS = 1500
ESTIMATED_INPUT_LIMIT = 3000
OUTPUT_LIMIT = 512
PER_CALL = ESTIMATED_INPUT_LIMIT * INPUT_NANODOLLARS + OUTPUT_LIMIT * OUTPUT_NANODOLLARS
BRANCH = 'refs/heads/improve/chatbot-shared-migration'
REPOSITORY = 'Yeargao/shelter_complete_ready'
MODES = ('rule_based', 'llm_first', 'hybrid')
LEDGER_PATH = 'research/gemini_budget.json'


def committed_ledger(ledger, revision):
    if len(revision) != 40 or any(c not in '0123456789abcdef' for c in revision):
        raise BudgetDenied('missing exact trusted ledger revision')
    chain = subprocess.check_output(
        ['git', 'log', '--first-parent', '--reverse', '--format=%H', revision, '--', LEDGER_PATH],
        text=True).splitlines()
    previous = None
    for commit in chain:
        snapshot = json.loads(subprocess.check_output(['git', 'show', f'{commit}:{LEDGER_PATH}']))
        if previous is not None:
            verify_append_only(previous, snapshot)
        previous = snapshot
    if previous is None or previous != json.loads(Path(ledger).read_bytes()):
        raise BudgetDenied('ledger file differs from trusted Git history')


def authorized(ledger, revision, repetitions):
    if (os.getenv('GITHUB_ACTIONS') != 'true' or os.getenv('GITHUB_EVENT_NAME') != 'workflow_dispatch'
            or os.getenv('GITHUB_REF') != BRANCH or os.getenv('GITHUB_REPOSITORY') != REPOSITORY):
        raise BudgetDenied('requires trusted manual workflow on the improvement branch')
    if not os.getenv('CHATBOT_TEST_GEMINI_API_KEY'):
        raise BudgetDenied('missing_key')
    committed_ledger(ledger, revision)
    # Real research runs are disabled independently of historical allocations.
    # Keep the existing fixture/Mock experiments and historic receipts intact.
    if json.loads(Path(ledger).read_bytes()).get('policy', {}).get('real_transport_enabled') is not True:
        raise BudgetDenied('real Gemini research disabled by owner zero-paid policy')
    allocation = load_allocation(ledger, os.environ['GITHUB_RUN_ID'], os.environ['GITHUB_RUN_ATTEMPT'])
    sha = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    if (allocation.get('code_sha') != sha or allocation['model'] != MODEL
            or not allocation.get('provider_model_version') or allocation['pricing_source'] != PRICE_URL
            or allocation.get('pricing_date') != date.today().isoformat()):
        raise BudgetDenied('allocation model, tested SHA or pricing date mismatch')
    corpus, digest, _, protocol_digest = validate()
    if (allocation.get('dataset_sha256') != digest or allocation.get('protocol_sha256') != protocol_digest
            or allocation.get('repetitions') != repetitions):
        raise BudgetDenied('allocation does not bind the approved experiment')
    # Every scripted turn could require a call, plus date and note clarification
    # on each report. Case and per-turn transport guards enforce this envelope.
    worst_case = 2 * repetitions * sum(
        len(case['turns']) + 2 * sum(turn[2] == 'staff_report' for turn in case['turns'])
        for case in corpus['cases']
    )
    if allocation['attempts'] < worst_case or allocation['estimated_nanodollars'] < worst_case * PER_CALL:
        raise BudgetDenied('allocation cannot cover the complete paired group')
    return allocation


def provider_factory(allocation, db, repeat):
    @contextmanager
    def provider(mode):
        import llm_service
        transport = llm_service.gemini_call
        ledger = AttemptLedger(db, allocation)

        def guarded(instruction, content, schema, maximum, model=None):
            context = research_turn.get()
            if (mode == 'rule_based' or not context or not isinstance(content, str)
                    or model not in (None, MODEL) or maximum > OUTPUT_LIMIT):
                raise BudgetDenied('provider request outside research contract')
            size = len(llm_service.canonical([instruction, content, schema]).encode('utf-8')) + 256
            if size > ESTIMATED_INPUT_LIMIT:
                raise BudgetDenied('provider input exceeds reserved envelope')
            case_id, turn = context
            if not case_id:
                raise BudgetDenied('provider request has no frozen scenario ID')
            identity = f'{repeat}:{mode}:{case_id}:{turn}'
            # One network attempt per turn. No automatic retries or model substitution.
            ledger.reserve(identity, 0, PER_CALL)
            try:
                body = transport(instruction, content, schema, maximum, MODEL)
            except Exception:
                ledger.settle(identity, 0, 'provider_error')
                raise
            usage = body.get('usageMetadata', {})
            output = usage.get('totalTokenCount')
            input_tokens = usage.get('promptTokenCount')
            output_tokens = output - input_tokens if type(output) is int and type(input_tokens) is int and output >= input_tokens else None
            if body.get('modelVersion') != allocation['provider_model_version']:
                ledger.settle(identity, 0, 'provider_version_mismatch', input_tokens, output_tokens)
                ledger.halt('provider_version_mismatch')
                raise BudgetDenied('provider did not return the allocated version')
            if ((type(input_tokens) is int and input_tokens > ESTIMATED_INPUT_LIMIT)
                    or (type(output_tokens) is int and output_tokens > OUTPUT_LIMIT)):
                ledger.settle(identity, 0, 'provider_usage_exceeded_estimate', input_tokens, output_tokens)
                ledger.halt('provider_usage_exceeded_estimate')
                raise BudgetDenied('provider usage exceeded reserved estimate')
            ledger.settle(identity, 0, 'provider_returned', input_tokens, output_tokens)
            return body

        env = {
            'LLM_ENABLED': '0' if mode == 'rule_based' else '1',
            'LLM_DATA_APPROVED': '1', 'GEMINI_MODEL': MODEL,
            'GEMINI_API_KEY': os.environ['CHATBOT_TEST_GEMINI_API_KEY'],
            'LLM_MAX_OUTPUT_TOKENS': str(OUTPUT_LIMIT),
            'LLM_MAX_REQUESTS_PER_DAY': str(allocation['attempts']),
            'LLM_MAX_REQUESTS_PER_MINUTE': str(allocation['attempts']),
            'LLM_MAX_INPUT_TOKENS_PER_MINUTE': str(allocation['attempts'] * ESTIMATED_INPUT_LIMIT),
        }
        with patch.dict(os.environ, env), patch.object(llm_service, 'gemini_call', guarded):
            yield
    return provider


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--ledger', required=True)
    p.add_argument('--ledger-revision', default='')
    p.add_argument('--output', required=True)
    p.add_argument('--repetitions', type=int, choices=(1, 2, 3), default=3)
    p.add_argument('--mode', choices=MODES)
    p.add_argument('--repeat', type=int)
    args = p.parse_args()
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    try:
        allocation = authorized(args.ledger, args.ledger_revision, args.repetitions)
    except BudgetDenied as exc:
        (out / 'status.json').write_text(json.dumps({'status': 'blocked', 'reason': str(exc)}), encoding='utf-8')
        return 2
    ledger = out / 'attempts.sqlite3'
    if args.mode:
        if args.repeat not in range(1, args.repetitions + 1):
            p.error('invalid repetition')
        return scenarios(['--mode', args.mode, '--output', str(out / f'{args.repeat}-{args.mode}.json')],
                         provider=provider_factory(allocation, ledger, args.repeat),
                         experimental_layer='real')
    results = []
    for repeat in range(1, args.repetitions + 1):
        for mode in MODES:
            child = subprocess.run([sys.executable, __file__, '--ledger', args.ledger,
                                    '--ledger-revision', args.ledger_revision, '--output', args.output,
                                    '--repetitions', str(args.repetitions), '--repeat', str(repeat), '--mode', mode],
                                   check=False)
            results.append({'mode': mode, 'repeat': repeat, 'exit_code': child.returncode})
    totals = AttemptLedger(ledger, allocation).totals()
    status = 'executed' if totals['attempts'] else 'no_provider_attempts'
    (out / 'status.json').write_text(json.dumps({
        'status': status, 'model': MODEL, 'results': results, 'usage': totals,
        'input_nanodollars_per_token': INPUT_NANODOLLARS,
        'output_nanodollars_per_token': OUTPUT_NANODOLLARS,
    }), encoding='utf-8')
    return int(not totals['attempts'] or any(item['exit_code'] for item in results))


if __name__ == '__main__':
    raise SystemExit(main())
