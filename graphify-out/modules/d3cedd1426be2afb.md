# tests/run_amendment_workflows.py

Source SHA: `4f4552d7cbf548ba89c5169064ecc9be88ae1bc5`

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

## Supplemental Python import locations (source leads, not graph edges)
Showing 7 of 7 candidate locations. Verify runtime resolution.
- in: `backend/agent_evaluation.py` — import at `backend/agent_evaluation.py:L279`
- out: `backend/care_workflow.py` — import at `tests/run_amendment_workflows.py:L37`
- out: `tests/hybrid_corpus.py` — import at `tests/run_amendment_workflows.py:L23`
- out: `tests/run_hybrid_scenarios.py` — import at `tests/run_amendment_workflows.py:L22`
- out: `tests/run_mock_chatbot_experiment.py` — import at `tests/run_amendment_workflows.py:L143`
- out: `tests/test_agent_live_api.py` — import at `tests/run_amendment_workflows.py:L25`
- out: `tests/test_amendment_acceptance.py` — import at `tests/run_amendment_workflows.py:L24`

## Test leads (verify actual coverage)
- `tests/hybrid_corpus.py`
- `tests/run_amendment_workflows.py`
- `tests/run_hybrid_scenarios.py`
- `tests/run_mock_chatbot_experiment.py`
- `tests/test_agent_live_api.py`
- `tests/test_amendment_acceptance.py`
