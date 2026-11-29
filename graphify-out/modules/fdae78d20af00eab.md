# tests/test_stage2_integration.py

Source SHA: `02a01e74c65f4598127207fb3999d91ef98de2e2`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_stage2_integration.py — `tests/test_stage2_integration.py:L1`
- Read-only integration checks for shipped model/data artifacts. — `tests/test_stage2_integration.py:L1`
- TestStage2Integration — `tests/test_stage2_integration.py:L13`
- .test_arbitrary_age_competing_risks() — `tests/test_stage2_integration.py:L14`
- .test_forecast_uses_database_and_real_metrics() — `tests/test_stage2_integration.py:L27`
- .test_evaluation_is_loaded() — `tests/test_stage2_integration.py:L43`

## Cross-module dependency leads
- out: `backend/stage2_service.py` (calls)
- out: `backend/stage2_service.py` (imports_from)

## Test leads (verify actual coverage)
- `tests/test_stage2_integration.py`
