# tests/run_amendment_workflows.py

Source SHA: `9751655ff3b33384033a1b191b602209410e7435`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- run_amendment_workflows.py — `tests/run_amendment_workflows.py:L1`
- Operational v3 workflow evaluation, separate from the immutable v2 experiment.… — `tests/run_amendment_workflows.py:L1`
- run_new() — `tests/run_amendment_workflows.py:L121`
- main() — `tests/run_amendment_workflows.py:L137`
- snapshot() — `tests/run_amendment_workflows.py:L28`
- execute() — `tests/run_amendment_workflows.py:L36`

## Cross-module dependency leads
- in: `backend/agent_evaluation.py` (calls)
- out: `tests/hybrid_corpus.py` (calls)
- out: `tests/hybrid_corpus.py` (imports)
- out: `tests/hybrid_corpus.py` (imports_from)
- out: `tests/run_hybrid_scenarios.py` (calls)
- out: `tests/run_hybrid_scenarios.py` (imports)
- out: `tests/run_mock_chatbot_experiment.py` (calls)
- out: `tests/run_mock_chatbot_experiment.py` (imports)
- out: `tests/test_agent_live_api.py` (imports)
- out: `tests/test_amendment_acceptance.py` (imports_from)

## Test leads (verify actual coverage)
- `tests/hybrid_corpus.py`
- `tests/run_amendment_workflows.py`
- `tests/run_hybrid_scenarios.py`
- `tests/run_mock_chatbot_experiment.py`
- `tests/test_agent_live_api.py`
- `tests/test_amendment_acceptance.py`
