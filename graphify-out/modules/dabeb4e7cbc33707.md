# tests/test_consistency_diagnostic.py

Source SHA: `de0bdd3d9532f0101a401b7b38bc188e399a5374`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_consistency_diagnostic.py — `tests/test_consistency_diagnostic.py:L1`
- Exercise the read-only consistency diagnostic against a disposable SQLite… — `tests/test_consistency_diagnostic.py:L1`
- DiagnosticTest — `tests/test_consistency_diagnostic.py:L17`
- .test_incremental_rule_ids_against_independent_state_model() — `tests/test_consistency_diagnostic.py:L18`
- .test_reports_real_inconsistency_without_writing() — `tests/test_consistency_diagnostic.py:L191`
- .test_multi_seed_full_reference_across_dirty_scopes_and_dates() — `tests/test_consistency_diagnostic.py:L60`
- Independent review-rule oracle; no calls to inspect() in expected results. — `tests/test_consistency_diagnostic.py:L61`
- expected() — `tests/test_consistency_diagnostic.py:L92`
- add() — `tests/test_consistency_diagnostic.py:L99`

## Cross-module dependency leads
- in: `scripts/document_review.py` (indirect_call)
- in: `tests/test_document_governance.py` (indirect_call)

## Supplemental Python import locations (source leads, not graph edges)
Showing 2 of 2 candidate locations. Verify runtime resolution.
- out: `backend/consistency_audit.py` — import at `tests/test_consistency_diagnostic.py:L20`
- out: `backend/consistency_audit.py` — import at `tests/test_consistency_diagnostic.py:L66`

## Test leads (verify actual coverage)
- `tests/test_consistency_diagnostic.py`
- `tests/test_document_governance.py`
