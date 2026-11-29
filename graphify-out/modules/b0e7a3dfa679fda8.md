# tests/test_chat_report_drafts.py

Source SHA: `82ee748b48313d2254d5208a3fb51ffed6a53f2a`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_chat_report_drafts.py — `tests/test_chat_report_drafts.py:L1`
- Real HTTP regression for server-owned drafts on an isolated database. — `tests/test_chat_report_drafts.py:L1`
- .test_temporal_query_fallback_resolves_literal_relative_date_once() — `tests/test_chat_report_drafts.py:L104`
- fake() — `tests/test_chat_report_drafts.py:L106`
- DraftTests — `tests/test_chat_report_drafts.py:L11`
- .make() — `tests/test_chat_report_drafts.py:L12`
- .test_temporal_comparison_not_fabricated_as_range() — `tests/test_chat_report_drafts.py:L122`
- fake() — `tests/test_chat_report_drafts.py:L123`
- .test_invalid_literal_date_does_not_call_model() — `tests/test_chat_report_drafts.py:L136`
- .test_temporal_selection_rejects_invented_or_missing_candidates() — `tests/test_chat_report_drafts.py:L144`
- .test_selected_task_short_outcome() — `tests/test_chat_report_drafts.py:L167`
- .test_numbered_outcome_uses_only_current_authorized_task() — `tests/test_chat_report_drafts.py:L177`
- .action() — `tests/test_chat_report_drafts.py:L18`
- .test_numbered_outcome_revalidates_reassigned_task() — `tests/test_chat_report_drafts.py:L188`
- .test_numbered_task_candidates_are_scoped_and_do_not_write() — `tests/test_chat_report_drafts.py:L196`
- reply() — `tests/test_chat_report_drafts.py:L199`
- .query_business_reports() — `tests/test_chat_report_drafts.py:L214`
- .test_injection_does_not_create_report_draft() — `tests/test_chat_report_drafts.py:L218`
- .status() — `tests/test_chat_report_drafts.py:L22`
- .test_negated_report_is_uncertain_and_does_not_create_draft() — `tests/test_chat_report_drafts.py:L224`
- .test_draft_cancel_and_unconfirmed_write() — `tests/test_chat_report_drafts.py:L236`
- .test_natural_cancel() — `tests/test_chat_report_drafts.py:L244`
- .test_cross_tab_supersession_and_idempotency() — `tests/test_chat_report_drafts.py:L251`
- .no_report() — `tests/test_chat_report_drafts.py:L26`
- .simultaneous_decisions() — `tests/test_chat_report_drafts.py:L267`
- call() — `tests/test_chat_report_drafts.py:L271`
- .test_concurrent_confirmation_single_effect() — `tests/test_chat_report_drafts.py:L281`
- .test_concurrent_cancel_and_confirm_linearizable() — `tests/test_chat_report_drafts.py:L293`
- .test_mixed_observation_with_uncertain_future_is_not_date_query() — `tests/test_chat_report_drafts.py:L30`
- .test_clinical_version_change_even_same_value() — `tests/test_chat_report_drafts.py:L309`
- .test_new_intake_invalidates_old_draft() — `tests/test_chat_report_drafts.py:L317`
- .test_wrong_user_session() — `tests/test_chat_report_drafts.py:L325`
- .test_reassignment_even_back_to_same_employee() — `tests/test_chat_report_drafts.py:L332`
- .test_animal_exit() — `tests/test_chat_report_drafts.py:L341`
- .test_changed_date() — `tests/test_chat_report_drafts.py:L348`

## Cross-module dependency leads
- out: `backend/chat_intent.py` (calls)
- out: `tests/test_agent_live_api.py` (imports)
- out: `tests/test_chatbot_browser_acceptance.py` (indirect_call)

## Test leads (verify actual coverage)
- `tests/test_agent_live_api.py`
- `tests/test_chat_report_drafts.py`
- `tests/test_chatbot_browser_acceptance.py`
