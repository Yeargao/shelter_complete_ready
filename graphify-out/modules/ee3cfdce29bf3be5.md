# tests/test_local_minimal_update.py

Source SHA: `e5fd144e17dc9e3f03de6a2c1da4ec60c30df035`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_local_minimal_update.py — `tests/test_local_minimal_update.py:L1`
- Focused regression tests; only a temporary copy of SQLite is ever written. — `tests/test_local_minimal_update.py:L1`
- LocalUpdateTests — `tests/test_local_minimal_update.py:L16`
- .setUpClass() — `tests/test_local_minimal_update.py:L18`
- .tearDownClass() — `tests/test_local_minimal_update.py:L52`
- .test_same_injury_not_regenerated_on_refresh() — `tests/test_local_minimal_update.py:L60`
- .test_completed_report_direct_note_update_is_rejected_without_writes() — `tests/test_local_minimal_update.py:L73`
- .test_medical_result_change_is_rejected() — `tests/test_local_minimal_update.py:L94`

## Cross-module dependency leads
- No static cross-module edge found; verify imports and callers.

## Test leads (verify actual coverage)
- `tests/test_local_minimal_update.py`
