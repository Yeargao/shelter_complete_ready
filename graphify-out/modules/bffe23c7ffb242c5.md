# backend/recovery_projection.py

Source SHA: `8f3e56f515ae3449a60be6c12bf0a955cc83d8e3`

## Purpose
Backend source; inspect actual entry points before editing.

## Modification constraints
Verify permissions, database effects, compatibility and existing tests.

## Entry points and symbols
- recovery_projection.py — `backend/recovery_projection.py:L1`
- Append-only observed projection history for tasks, issues and clinical rows. A… — `backend/recovery_projection.py:L1`
- metrics() — `backend/recovery_projection.py:L105`
- verify() — `backend/recovery_projection.py:L119`
- canonical() — `backend/recovery_projection.py:L128`
- scope_column() — `backend/recovery_projection.py:L30`
- scope_expr() — `backend/recovery_projection.py:L33`
- migrate() — `backend/recovery_projection.py:L39`
- obj() — `backend/recovery_projection.py:L57`
- key() — `backend/recovery_projection.py:L58`
- insert() — `backend/recovery_projection.py:L59`
- version() — `backend/recovery_projection.py:L77`
- audit() — `backend/recovery_projection.py:L81`
- An authenticated operation annotation, not a guessed actor for SQL triggers. — `backend/recovery_projection.py:L82`
- replay() — `backend/recovery_projection.py:L87`

## Cross-module dependency leads
- in: `backend/care_recovery.py` (calls)
- in: `backend/care_recovery.py` (imports)
- in: `backend/low_memory_runtime.py` (calls)
- in: `tests/test_recovery_acceptance_tools.py` (imports)
- in: `tests/test_recovery_v4.py` (imports)
- in: `tests/test_recovery_v5.py` (imports)
- in: `tests/test_recovery_v6.py` (imports)
- out: `backend/stay_scope.py` (imports)

## Supplemental Python import locations (source leads, not graph edges)
Showing 6 of 6 candidate locations. Verify runtime resolution.
- in: `backend/care_recovery.py` — import at `backend/care_recovery.py:L18`
- in: `tests/test_recovery_acceptance_tools.py` — import at `tests/test_recovery_acceptance_tools.py:L4`
- in: `tests/test_recovery_v4.py` — import at `tests/test_recovery_v4.py:L13`
- in: `tests/test_recovery_v5.py` — import at `tests/test_recovery_v5.py:L13`
- in: `tests/test_recovery_v6.py` — import at `tests/test_recovery_v6.py:L8`
- out: `backend/stay_scope.py` — import at `backend/recovery_projection.py:L9`

## Test leads (verify actual coverage)
- `tests/test_recovery_acceptance_tools.py`
- `tests/test_recovery_v4.py`
- `tests/test_recovery_v5.py`
- `tests/test_recovery_v6.py`
