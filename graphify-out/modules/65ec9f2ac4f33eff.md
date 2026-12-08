# tests/test_resource_translation_cache.py

Source SHA: `ba6483748fe734a34676ddd23afebfca6a1a9606`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_resource_translation_cache.py — `tests/test_resource_translation_cache.py:L1`
- TranslationTests — `tests/test_resource_translation_cache.py:L10`
- .setUp() — `tests/test_resource_translation_cache.py:L11`
- .get() — `tests/test_resource_translation_cache.py:L16`
- .test_hit_verifies_assets() — `tests/test_resource_translation_cache.py:L18`
- .test_version_preprocess_and_query() — `tests/test_resource_translation_cache.py:L20`
- .test_manifest_change() — `tests/test_resource_translation_cache.py:L22`
- .test_missing_asset_hit_fails_closed() — `tests/test_resource_translation_cache.py:L24`
- .test_worker_failure_not_cached() — `tests/test_resource_translation_cache.py:L28`
- .test_capacity_and_ttl() — `tests/test_resource_translation_cache.py:L32`
- .test_concurrent_same_key_one_worker() — `tests/test_resource_translation_cache.py:L35`
- .test_manifest_changed_during_worker() — `tests/test_resource_translation_cache.py:L38`
- work() — `tests/test_resource_translation_cache.py:L39`

## Cross-module dependency leads
- out: `backend/resource_translation_cache.py` (calls)
- out: `backend/resource_translation_cache.py` (imports_from)
- out: `backend/resource_translation_cache.py` (uses)

## Supplemental Python import locations (source leads, not graph edges)
Showing 1 of 1 candidate locations. Verify runtime resolution.
- out: `backend/resource_translation_cache.py` — import at `tests/test_resource_translation_cache.py:L8`

## Test leads (verify actual coverage)
- `tests/test_resource_translation_cache.py`
