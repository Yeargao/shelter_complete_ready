# tests/test_resource_schedule_coalesce.py

Source SHA: `6361a0a87b6ff964525be352693fc3bfb03b1b36`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_resource_schedule_coalesce.py — `tests/test_resource_schedule_coalesce.py:L1`
- CoalesceTests — `tests/test_resource_schedule_coalesce.py:L14`
- .setUp() — `tests/test_resource_schedule_coalesce.py:L15`
- .test_cross_intent_reuse_but_not_plan_or_mutation() — `tests/test_resource_schedule_coalesce.py:L18`
- .test_manual_repeat_recomputes() — `tests/test_resource_schedule_coalesce.py:L23`
- .test_revision_and_expiry() — `tests/test_resource_schedule_coalesce.py:L25`
- .test_no_failure_cache() — `tests/test_resource_schedule_coalesce.py:L28`
- .test_no_unknown_cache() — `tests/test_resource_schedule_coalesce.py:L31`
- .test_bound() — `tests/test_resource_schedule_coalesce.py:L33`
- .test_unserializable_diagnostic_not_cached_or_lost() — `tests/test_resource_schedule_coalesce.py:L35`
- .test_concurrent_cross_intent() — `tests/test_resource_schedule_coalesce.py:L39`
- build() — `tests/test_resource_schedule_coalesce.py:L41`
- .test_wait_timeout_does_not_cancel_owner() — `tests/test_resource_schedule_coalesce.py:L49`
- build() — `tests/test_resource_schedule_coalesce.py:L51`
- .test_key_exact_inputs_and_db_identity() — `tests/test_resource_schedule_coalesce.py:L59`
- key() — `tests/test_resource_schedule_coalesce.py:L63`

## Cross-module dependency leads
- out: `backend/resource_schedule_coalesce.py` (calls)
- out: `backend/resource_schedule_coalesce.py` (imports_from)
- out: `backend/resource_schedule_coalesce.py` (uses)

## Supplemental Python import locations (source leads, not graph edges)
Showing 1 of 1 candidate locations. Verify runtime resolution.
- out: `backend/resource_schedule_coalesce.py` — import at `tests/test_resource_schedule_coalesce.py:L12`

## Test leads (verify actual coverage)
- `tests/test_resource_schedule_coalesce.py`
