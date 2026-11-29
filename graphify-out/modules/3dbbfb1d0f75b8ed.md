# tests/test_resource_coverage.py

Source SHA: `0f67b46cbbf5471de07ae12a1f208460ab2c2b35`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_resource_coverage.py — `tests/test_resource_coverage.py:L1`
- Integration coverage for the 80 active animals in the shipped SQLite. — `tests/test_resource_coverage.py:L1`
- TestResourceCoverage — `tests/test_resource_coverage.py:L15`
- .test_all_active_animals_get_conditioned_30_day_forecast() — `tests/test_resource_coverage.py:L16`
- .test_missing_resource_crosswalk_is_explicit_error() — `tests/test_resource_coverage.py:L37`

## Cross-module dependency leads
- out: `backend/stage2_service.py` (calls)
- out: `backend/stage2_service.py` (imports_from)

## Test leads (verify actual coverage)
- `tests/test_resource_coverage.py`
