# tests/test_clip_query_cache.py

Source SHA: `07265a7c3f9e6c4ffaeca0b45e9aee2be7909c1d`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_clip_query_cache.py — `tests/test_clip_query_cache.py:L1`
- TextCache — `tests/test_clip_query_cache.py:L12`
- .test_semantics_versions_expiration_and_capacity() — `tests/test_clip_query_cache.py:L13`
- encode() — `tests/test_clip_query_cache.py:L20`

## Cross-module dependency leads
- out: `backend/clip_query_cache.py` (imports)
- out: `backend/report_reversal.py` (indirect_call)

## Supplemental Python import locations (source leads, not graph edges)
Showing 1 of 1 candidate locations. Verify runtime resolution.
- out: `backend/clip_query_cache.py` — import at `tests/test_clip_query_cache.py:L9`

## Test leads (verify actual coverage)
- `tests/test_clip_query_cache.py`
