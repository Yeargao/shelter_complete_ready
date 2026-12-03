# backend/care_recovery.py

Source SHA: `0dfc6a5b906cb6a18261beb3170b90d39845c5ad`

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
- protection() — `backend/care_recovery.py:L307`
- request_correction() — `backend/care_recovery.py:L323`
- dump() — `backend/care_recovery.py:L34`
- requests() — `backend/care_recovery.py:L340`
- check_approval() — `backend/care_recovery.py:L353`
- decide() — `backend/care_recovery.py:L362`
- migrate() — `backend/care_recovery.py:L38`
- invalidate_requests() — `backend/care_recovery.py:L386`
- operation_hash() — `backend/care_recovery.py:L393`
- prior_operation() — `backend/care_recovery.py:L397`
- save_operation() — `backend/care_recovery.py:L404`
- notify_cancel() — `backend/care_recovery.py:L408`
- notifications() — `backend/care_recovery.py:L415`
- acknowledge() — `backend/care_recovery.py:L420`
- check_rereport() — `backend/care_recovery.py:L426`
- fact_review_preview() — `backend/care_recovery.py:L446`
- Read-only, versioned manager review. No raw clinical record is deleted. — `backend/care_recovery.py:L447`
- fact_reviews() — `backend/care_recovery.py:L490`
- review_fact() — `backend/care_recovery.py:L498`
- Manager attestation correction; a real record dispute is not record deletion.… — `backend/care_recovery.py:L499`
- build_preview() — `backend/care_recovery.py:L522`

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

## Supplemental Python import locations (source leads, not graph edges)
Showing 20 of 20 candidate locations. Verify runtime resolution.
- in: `backend/report_amendment.py` — import at `backend/report_amendment.py:L11`
- in: `backend/report_reversal.py` — import at `backend/report_reversal.py:L13`
- in: `tests/test_care_recovery.py` — import at `tests/test_care_recovery.py:L9`
- in: `tests/test_recovery_acceptance_tools.py` — import at `tests/test_recovery_acceptance_tools.py:L3`
- in: `tests/test_recovery_routes.py` — import at `tests/test_recovery_routes.py:L14`
- in: `tests/test_recovery_v3.py` — import at `tests/test_recovery_v3.py:L8`
- in: `tests/test_recovery_v4.py` — import at `tests/test_recovery_v4.py:L10`
- in: `tests/test_recovery_v5.py` — import at `tests/test_recovery_v5.py:L8`
- in: `tests/test_recovery_v6.py` — import at `tests/test_recovery_v6.py:L4`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L1194`
- out: `backend/annual_vaccine_schedule.py` — import at `backend/care_recovery.py:L21`
- out: `backend/cascade_compensation.py` — import at `backend/care_recovery.py:L19`
- out: `backend/clinical_record_correction.py` — import at `backend/care_recovery.py:L17`
- out: `backend/clinical_void.py` — import at `backend/care_recovery.py:L20`
- out: `backend/dependency_policy.py` — import at `backend/care_recovery.py:L15`
- out: `backend/historical_recovery.py` — import at `backend/care_recovery.py:L22`
- out: `backend/recovery_projection.py` — import at `backend/care_recovery.py:L18`
- out: `backend/report_history.py` — import at `backend/care_recovery.py:L13`
- out: `backend/stay_scope.py` — import at `backend/care_recovery.py:L14`
- out: `backend/task_journal.py` — import at `backend/care_recovery.py:L16`

## Test leads (verify actual coverage)
- `tests/test_care_recovery.py`
- `tests/test_recovery_acceptance_tools.py`
- `tests/test_recovery_routes.py`
- `tests/test_recovery_v3.py`
- `tests/test_recovery_v4.py`
- `tests/test_recovery_v5.py`
- `tests/test_recovery_v6.py`
