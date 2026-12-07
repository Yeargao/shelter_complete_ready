# tests/test_clip_query_cache.py

Source SHA: `093b3f70e4e9fc2b371ab4105bc7c6c4346725ba`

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
