# tests/test_recovery_v4.py

Source SHA: `b3d9ee3078eb067d2689e4456fceff0eb6752cd8`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_recovery_v4.py — `tests/test_recovery_v4.py:L1`
- V4 candidate tests using production-shaped records and shared compensation… — `tests/test_recovery_v4.py:L1`
- .test_other_dose_added_after_preview_is_stale() — `tests/test_recovery_v4.py:L101`
- .test_date_collision() — `tests/test_recovery_v4.py:L106`
- .test_stale_plan_or_external_change() — `tests/test_recovery_v4.py:L110`
- .test_annual_work_blocks_date_amendment() — `tests/test_recovery_v4.py:L116`
- .test_new_dependent_task_invalidates_preview() — `tests/test_recovery_v4.py:L122`
- .test_role_and_cross_stay() — `tests/test_recovery_v4.py:L127`
- .test_clinical_atomic_rollback() — `tests/test_recovery_v4.py:L134`
- .test_clinical_audit_is_immutable() — `tests/test_recovery_v4.py:L144`
- .test_projection_replay_workload_and_issue() — `tests/test_recovery_v4.py:L148`
- .test_projection_replacement_and_primary_key_change() — `tests/test_recovery_v4.py:L159`
- .test_projection_detects_uncaptured_drift() — `tests/test_recovery_v4.py:L164`
- .test_projection_no_changes_on_verify_and_migration() — `tests/test_recovery_v4.py:L170`
- .test_projection_actor_and_immutability() — `tests/test_recovery_v4.py:L174`
- .chain() — `tests/test_recovery_v4.py:L180`
- .plan() — `tests/test_recovery_v4.py:L186`
- .test_cascade_multilevel_and_atomic_writer() — `tests/test_recovery_v4.py:L187`
- .test_cascade_preserves_started_and_its_children() — `tests/test_recovery_v4.py:L199`
- .test_cascade_keeps_other_or_source() — `tests/test_recovery_v4.py:L203`
- .test_cascade_and_requires_every_source() — `tests/test_recovery_v4.py:L208`
- .test_cascade_cycle_rejected() — `tests/test_recovery_v4.py:L213`
- .test_cascade_cross_animal_rejected() — `tests/test_recovery_v4.py:L217`
- .test_cascade_stale_instance_fails_closed() — `tests/test_recovery_v4.py:L221`
- .test_cascade_new_manual_source_retained() — `tests/test_recovery_v4.py:L225`
- .test_cascade_independent_clinical_source_retained() — `tests/test_recovery_v4.py:L229`
- .test_cascade_rollback_all_rows_notifications_and_journal() — `tests/test_recovery_v4.py:L233`
- .test_exhaustive_three_valued_support() — `tests/test_recovery_v4.py:L242`
- .test_random_projection_matches_independent_model() — `tests/test_recovery_v4.py:L250`
- V4Tests — `tests/test_recovery_v4.py:L26`
- V4HTTPTests — `tests/test_recovery_v4.py:L265`
- .setUp() — `tests/test_recovery_v4.py:L266`
- .setUp() — `tests/test_recovery_v4.py:L27`
- .test_clinical_http_full_round_trip() — `tests/test_recovery_v4.py:L285`
- .test_projection_http_permissions() — `tests/test_recovery_v4.py:L296`

## Cross-module dependency leads
- in: `tests/test_recovery_acceptance_tools.py` (calls)
- in: `tests/test_recovery_acceptance_tools.py` (imports)
- in: `tests/test_recovery_v5.py` (calls)
- in: `tests/test_recovery_v5.py` (imports)
- in: `tests/test_recovery_v6.py` (calls)
- in: `tests/test_recovery_v6.py` (imports)
- in: `tests/test_recovery_v9.py` (calls)
- in: `tests/test_recovery_v9.py` (imports)
- out: `backend/care_recovery.py` (imports)
- out: `backend/cascade_compensation.py` (imports)
- out: `backend/clinical_record_correction.py` (imports)
- out: `backend/recovery_projection.py` (imports)
- out: `backend/report_history.py` (imports)
- out: `backend/task_journal.py` (imports)
- out: `tests/test_adoption_semantic_safety.py` (indirect_call)
- out: `tests/test_care_recovery.py` (calls)
- out: `tests/test_care_recovery.py` (imports)
- out: `tests/test_recovery_v3.py` (calls)
- out: `tests/test_recovery_v3.py` (imports)

## Supplemental Python import locations (source leads, not graph edges)
Showing 12 of 12 candidate locations. Verify runtime resolution.
- in: `tests/test_recovery_acceptance_tools.py` — import at `tests/test_recovery_acceptance_tools.py:L2`
- in: `tests/test_recovery_v5.py` — import at `tests/test_recovery_v5.py:L15`
- in: `tests/test_recovery_v6.py` — import at `tests/test_recovery_v6.py:L3`
- in: `tests/test_recovery_v9.py` — import at `tests/test_recovery_v9.py:L8`
- out: `backend/care_recovery.py` — import at `tests/test_recovery_v4.py:L10`
- out: `backend/cascade_compensation.py` — import at `tests/test_recovery_v4.py:L14`
- out: `backend/clinical_record_correction.py` — import at `tests/test_recovery_v4.py:L12`
- out: `backend/recovery_projection.py` — import at `tests/test_recovery_v4.py:L13`
- out: `backend/report_history.py` — import at `tests/test_recovery_v4.py:L11`
- out: `backend/task_journal.py` — import at `tests/test_recovery_v4.py:L15`
- out: `tests/test_care_recovery.py` — import at `tests/test_recovery_v4.py:L16`
- out: `tests/test_recovery_v3.py` — import at `tests/test_recovery_v4.py:L17`

## Test leads (verify actual coverage)
- `tests/test_adoption_semantic_safety.py`
- `tests/test_care_recovery.py`
- `tests/test_recovery_acceptance_tools.py`
- `tests/test_recovery_v3.py`
- `tests/test_recovery_v4.py`
- `tests/test_recovery_v5.py`
- `tests/test_recovery_v6.py`
- `tests/test_recovery_v9.py`
