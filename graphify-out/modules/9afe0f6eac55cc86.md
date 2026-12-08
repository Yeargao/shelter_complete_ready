# tests/test_recovery_v6.py

Source SHA: `fbd0e76ff21969ed52c72be3e7d574286c5931bb`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_recovery_v6.py — `tests/test_recovery_v6.py:L1`
- Independent dose evidence, preserving existing conservative blockers. — `tests/test_recovery_v6.py:L1`
- IndependentDoseTests — `tests/test_recovery_v6.py:L10`
- .setUp() — `tests/test_recovery_v6.py:L11`
- .second() — `tests/test_recovery_v6.py:L13`
- .setup_doses() — `tests/test_recovery_v6.py:L26`
- .preview() — `tests/test_recovery_v6.py:L31`
- .apply() — `tests/test_recovery_v6.py:L32`
- .test_preserve_independent_verified_dose() — `tests/test_recovery_v6.py:L33`
- .test_unverified_second_dose_blocks() — `tests/test_recovery_v6.py:L39`
- .test_changed_other_dose_blocks_and_stales() — `tests/test_recovery_v6.py:L42`
- .test_dependent_second_report_not_independent_for_cancellation() — `tests/test_recovery_v6.py:L47`

## Cross-module dependency leads
- out: `backend/care_recovery.py` (imports)
- out: `backend/clinical_record_correction.py` (imports)
- out: `backend/clinical_void.py` (imports)
- out: `backend/recovery_projection.py` (imports)
- out: `backend/report_history.py` (imports)
- out: `tests/test_adoption_semantic_safety.py` (indirect_call)
- out: `tests/test_recovery_v4.py` (calls)
- out: `tests/test_recovery_v4.py` (imports)

## Supplemental Python import locations (source leads, not graph edges)
Showing 6 of 6 candidate locations. Verify runtime resolution.
- out: `backend/care_recovery.py` — import at `tests/test_recovery_v6.py:L4`
- out: `backend/clinical_record_correction.py` — import at `tests/test_recovery_v6.py:L6`
- out: `backend/clinical_void.py` — import at `tests/test_recovery_v6.py:L5`
- out: `backend/recovery_projection.py` — import at `tests/test_recovery_v6.py:L8`
- out: `backend/report_history.py` — import at `tests/test_recovery_v6.py:L7`
- out: `tests/test_recovery_v4.py` — import at `tests/test_recovery_v6.py:L3`

## Test leads (verify actual coverage)
- `tests/test_adoption_semantic_safety.py`
- `tests/test_recovery_v4.py`
- `tests/test_recovery_v6.py`
