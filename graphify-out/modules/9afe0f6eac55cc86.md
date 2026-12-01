# tests/test_recovery_v6.py

Source SHA: `27dd0783790acaa0fdac0f73e94ee1a6eed8e4e0`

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
- out: `tests/test_recovery_v4.py` (calls)
- out: `tests/test_recovery_v4.py` (imports)

## Test leads (verify actual coverage)
- `tests/test_recovery_v4.py`
- `tests/test_recovery_v6.py`
