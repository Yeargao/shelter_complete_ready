# backend/clinical_void.py

Source SHA: `14516881a5c04a4c388455eef4461ed84afd3e60`

## Purpose
Backend source; inspect actual entry points before editing.

## Modification constraints
Verify permissions, database effects, compatibility and existing tests.

## Entry points and symbols
- clinical_void.py — `backend/clinical_void.py:L1`
- Explicit non-occurrence correction. Archive exact erroneous active rows, not… — `backend/clinical_void.py:L1`
- migrate() — `backend/clinical_void.py:L10`
- apply() — `backend/clinical_void.py:L140`
- audit() — `backend/clinical_void.py:L162`
- _independent_doses() — `backend/clinical_void.py:L25`
- Prove each preserved row has a distinct, currently verified source. Only… — `backend/clinical_void.py:L26`
- preview() — `backend/clinical_void.py:L54`

## Cross-module dependency leads
- in: `backend/care_recovery.py` (calls)
- in: `backend/care_recovery.py` (imports)
- in: `tests/test_recovery_v5.py` (imports)
- in: `tests/test_recovery_v6.py` (imports)
- out: `backend/clinical_record_correction.py` (calls)
- out: `backend/clinical_record_correction.py` (imports)
- out: `backend/report_history.py` (calls)
- out: `backend/report_history.py` (imports)

## Test leads (verify actual coverage)
- `tests/test_recovery_v5.py`
- `tests/test_recovery_v6.py`
