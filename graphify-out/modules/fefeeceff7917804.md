# tests/test_offline_adoption.py

Source SHA: `0a42f1229c32492ab167f62797dad52682498158`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_offline_adoption.py — `tests/test_offline_adoption.py:L1`
- Acceptance on disposable copies of the checked-in synthetic seed. — `tests/test_offline_adoption.py:L1`
- .test_native_full_seed_and_shap() — `tests/test_offline_adoption.py:L126`
- OfflineAdoptionTests — `tests/test_offline_adoption.py:L21`
- .setUp() — `tests/test_offline_adoption.py:L22`
- .test_merge_twice_preserves_business_tables() — `tests/test_offline_adoption.py:L40`
- business_dump() — `tests/test_offline_adoption.py:L41`
- .test_wal_backup_keeps_committed_rows_and_refuses_to_overwrite() — `tests/test_offline_adoption.py:L50`
- .test_merge_rejects_changed_stay_and_rolls_back_schema() — `tests/test_offline_adoption.py:L65`
- .test_name_change_keeps_result_but_feature_change_is_stale() — `tests/test_offline_adoption.py:L73`
- result() — `tests/test_offline_adoption.py:L77`
- .test_runtime_http_without_native_model() — `tests/test_offline_adoption.py:L84`

## Cross-module dependency leads
- out: `backend/adoption_showcase.py` (imports_from)
- out: `backend/offline_adoption.py` (calls)
- out: `backend/offline_adoption.py` (imports_from)
- out: `scripts/offline_analysis.py` (calls)
- out: `scripts/offline_analysis.py` (imports_from)

## Supplemental Python import locations (source leads, not graph edges)
Showing 3 of 3 candidate locations. Verify runtime resolution.
- out: `backend/adoption_showcase.py` — import at `tests/test_offline_adoption.py:L14`
- out: `backend/offline_adoption.py` — import at `tests/test_offline_adoption.py:L15`
- out: `scripts/offline_analysis.py` — import at `tests/test_offline_adoption.py:L16`

## Test leads (verify actual coverage)
- `tests/test_offline_adoption.py`
