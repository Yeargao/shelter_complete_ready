# backend/recovery_projection.py

Source SHA: `bde1b382aa460c8754d93e41d299446dfb3c0277`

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
- in: `tests/test_recovery_acceptance_tools.py` (imports)
- in: `tests/test_recovery_v4.py` (imports)
- in: `tests/test_recovery_v5.py` (imports)
- in: `tests/test_recovery_v6.py` (imports)
- out: `backend/stay_scope.py` (imports)

## Test leads (verify actual coverage)
- `tests/test_recovery_acceptance_tools.py`
- `tests/test_recovery_v4.py`
- `tests/test_recovery_v5.py`
- `tests/test_recovery_v6.py`
