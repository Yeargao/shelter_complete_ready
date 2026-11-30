# backend/care_recovery.py

Source SHA: `62e275de3131de49fce1299353e49b800a6a1a8e`

## Purpose
Care rules, outcomes or language mapping.

## Modification constraints
Preserve valid outcomes and transition rules; avoid duplicate business writers.

## Entry points and symbols
- care_recovery.py — `backend/care_recovery.py:L1`
- Additive recovery policies; caller owns the authenticated SQLite transaction.… — `backend/care_recovery.py:L1`
- capture_effects() — `backend/care_recovery.py:L103`
- field_snapshot() — `backend/care_recovery.py:L144`
- replay_plan() — `backend/care_recovery.py:L150`
- Pure read: rebuild only fields for which a complete captured chain is known. — `backend/care_recovery.py:L151`
- apply_replay() — `backend/care_recovery.py:L191`
- Must be called under BEGIN IMMEDIATE after preview revalidation. — `backend/care_recovery.py:L192`
- withdrawal_replay() — `backend/care_recovery.py:L206`
- Completion retains a trusted non-procedure observation; correction replays it. — `backend/care_recovery.py:L207`
- apply_withdrawal_replay() — `backend/care_recovery.py:L214`
- downstream() — `backend/care_recovery.py:L227`
- Scoped report-instance traversal. Supports are not new causal creation. Returns… — `backend/care_recovery.py:L228`
- stamp() — `backend/care_recovery.py:L30`
- protection() — `backend/care_recovery.py:L301`
- request_correction() — `backend/care_recovery.py:L317`
- requests() — `backend/care_recovery.py:L334`
- dump() — `backend/care_recovery.py:L34`
- check_approval() — `backend/care_recovery.py:L347`
- decide() — `backend/care_recovery.py:L356`
- migrate() — `backend/care_recovery.py:L38`
- invalidate_requests() — `backend/care_recovery.py:L380`
- operation_hash() — `backend/care_recovery.py:L387`
- prior_operation() — `backend/care_recovery.py:L391`
- save_operation() — `backend/care_recovery.py:L398`
- notify_cancel() — `backend/care_recovery.py:L402`
- notifications() — `backend/care_recovery.py:L409`
- acknowledge() — `backend/care_recovery.py:L414`
- check_rereport() — `backend/care_recovery.py:L420`
- fact_review_preview() — `backend/care_recovery.py:L440`
- Read-only, versioned manager review. No raw clinical record is deleted. — `backend/care_recovery.py:L441`
- fact_reviews() — `backend/care_recovery.py:L484`
- review_fact() — `backend/care_recovery.py:L492`
- Manager attestation correction; a real record dispute is not record deletion.… — `backend/care_recovery.py:L493`
- build_preview() — `backend/care_recovery.py:L516`

## Cross-module dependency leads
- in: `backend/report_amendment.py` (calls)
- in: `backend/report_amendment.py` (imports)
- in: `backend/report_reversal.py` (calls)
- in: `backend/report_reversal.py` (imports)
- in: `tests/test_care_recovery.py` (imports)
- in: `tests/test_recovery_acceptance_tools.py` (imports)
- in: `tests/test_recovery_routes.py` (imports)
- in: `tests/test_recovery_v3.py` (imports)
- in: `tests/test_recovery_v4.py` (imports)
- in: `tests/test_recovery_v5.py` (imports)
- in: `tests/test_recovery_v6.py` (imports)
- out: `backend/annual_vaccine_schedule.py` (calls)
- out: `backend/annual_vaccine_schedule.py` (imports)
- out: `backend/cascade_compensation.py` (calls)
- out: `backend/cascade_compensation.py` (imports)
- out: `backend/clinical_record_correction.py` (calls)
- out: `backend/clinical_record_correction.py` (imports)
- out: `backend/clinical_void.py` (calls)
- out: `backend/clinical_void.py` (imports)
- out: `backend/dependency_policy.py` (calls)
- out: `backend/dependency_policy.py` (imports)
- out: `backend/historical_recovery.py` (imports)
- out: `backend/recovery_projection.py` (calls)
- out: `backend/recovery_projection.py` (imports)
- out: `backend/report_history.py` (calls)
- out: `backend/report_history.py` (imports)
- out: `backend/stay_scope.py` (calls)
- out: `backend/stay_scope.py` (imports)
- out: `backend/task_journal.py` (calls)
- out: `backend/task_journal.py` (imports)

## Test leads (verify actual coverage)
- `tests/test_care_recovery.py`
- `tests/test_recovery_acceptance_tools.py`
- `tests/test_recovery_routes.py`
- `tests/test_recovery_v3.py`
- `tests/test_recovery_v4.py`
- `tests/test_recovery_v5.py`
- `tests/test_recovery_v6.py`
