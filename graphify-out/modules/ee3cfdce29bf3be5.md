# tests/test_local_minimal_update.py

Source SHA: `2d9a9c71c98b400339f48c9d5744fdd95603a73c`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_local_minimal_update.py — `tests/test_local_minimal_update.py:L1`
- Focused regression tests; only a temporary copy of SQLite is ever written. — `tests/test_local_minimal_update.py:L1`
- .test_stage2_metrics_still_use_saved_files() — `tests/test_local_minimal_update.py:L104`
- LocalUpdateTests — `tests/test_local_minimal_update.py:L15`
- .setUpClass() — `tests/test_local_minimal_update.py:L17`
- .tearDownClass() — `tests/test_local_minimal_update.py:L49`
- .test_same_injury_not_regenerated_on_refresh() — `tests/test_local_minimal_update.py:L58`
- .test_completed_report_note_update_is_in_place() — `tests/test_local_minimal_update.py:L71`
- .test_medical_result_change_is_rejected() — `tests/test_local_minimal_update.py:L93`

## Cross-module dependency leads
- out: `backend/stage2_service.py` (calls)

## Test leads (verify actual coverage)
- `tests/test_local_minimal_update.py`
