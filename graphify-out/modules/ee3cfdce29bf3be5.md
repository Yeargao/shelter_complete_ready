# tests/test_local_minimal_update.py

Source SHA: `6561f0e3c4a5ac12fb684079c31b9c19cecf75b6`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_local_minimal_update.py — `tests/test_local_minimal_update.py:L1`
- Focused regression tests; only a temporary copy of SQLite is ever written. — `tests/test_local_minimal_update.py:L1`
- LocalUpdateTests — `tests/test_local_minimal_update.py:L15`
- .setUpClass() — `tests/test_local_minimal_update.py:L17`
- .tearDownClass() — `tests/test_local_minimal_update.py:L46`
- .test_same_injury_not_regenerated_on_refresh() — `tests/test_local_minimal_update.py:L55`
- .test_completed_report_note_update_is_in_place() — `tests/test_local_minimal_update.py:L68`
- .test_medical_result_change_is_rejected() — `tests/test_local_minimal_update.py:L90`

## Cross-module dependency leads
- No static cross-module edge found; verify imports and callers.

## Test leads (verify actual coverage)
- `tests/test_local_minimal_update.py`
