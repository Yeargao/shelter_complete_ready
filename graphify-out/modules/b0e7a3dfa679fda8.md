# tests/test_chat_report_drafts.py

Source SHA: `8c2c91931746a0469b2f7ad450c1f4945551f33c`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_chat_report_drafts.py — `tests/test_chat_report_drafts.py:L1`
- Real HTTP regression for server-owned drafts on an isolated database. — `tests/test_chat_report_drafts.py:L1`
- .test_selected_task_short_outcome() — `tests/test_chat_report_drafts.py:L104`
- DraftTests — `tests/test_chat_report_drafts.py:L11`
- .test_numbered_outcome_uses_only_current_authorized_task() — `tests/test_chat_report_drafts.py:L114`
- .make() — `tests/test_chat_report_drafts.py:L12`
- .test_numbered_outcome_revalidates_reassigned_task() — `tests/test_chat_report_drafts.py:L125`
- .test_numbered_task_candidates_are_scoped_and_do_not_write() — `tests/test_chat_report_drafts.py:L133`
- reply() — `tests/test_chat_report_drafts.py:L136`
- .query_business_reports() — `tests/test_chat_report_drafts.py:L151`
- .test_injection_does_not_create_report_draft() — `tests/test_chat_report_drafts.py:L155`
- .test_negated_report_is_uncertain_and_does_not_create_draft() — `tests/test_chat_report_drafts.py:L161`
- .test_draft_cancel_and_unconfirmed_write() — `tests/test_chat_report_drafts.py:L173`
- .action() — `tests/test_chat_report_drafts.py:L18`
- .test_natural_cancel() — `tests/test_chat_report_drafts.py:L181`
- .test_cross_tab_supersession_and_idempotency() — `tests/test_chat_report_drafts.py:L188`
- .simultaneous_decisions() — `tests/test_chat_report_drafts.py:L204`
- call() — `tests/test_chat_report_drafts.py:L208`
- .test_concurrent_confirmation_single_effect() — `tests/test_chat_report_drafts.py:L218`
- .status() — `tests/test_chat_report_drafts.py:L22`
- .test_concurrent_cancel_and_confirm_linearizable() — `tests/test_chat_report_drafts.py:L230`
- .test_clinical_version_change_even_same_value() — `tests/test_chat_report_drafts.py:L246`
- .test_new_intake_invalidates_old_draft() — `tests/test_chat_report_drafts.py:L254`
- .no_report() — `tests/test_chat_report_drafts.py:L26`
- .test_wrong_user_session() — `tests/test_chat_report_drafts.py:L262`
- .test_reassignment_even_back_to_same_employee() — `tests/test_chat_report_drafts.py:L269`
- .test_animal_exit() — `tests/test_chat_report_drafts.py:L278`
- .test_changed_date() — `tests/test_chat_report_drafts.py:L285`
- .test_expiration() — `tests/test_chat_report_drafts.py:L292`
- .test_mixed_observation_with_uncertain_future_is_not_date_query() — `tests/test_chat_report_drafts.py:L30`
- .test_writer_failure_rolls_back() — `tests/test_chat_report_drafts.py:L300`
- .test_collecting_then_pending_date() — `tests/test_chat_report_drafts.py:L313`
- .page_send() — `tests/test_chat_report_drafts.py:L328`
- .test_page_task_creates_owned_draft() — `tests/test_chat_report_drafts.py:L332`
- .test_page_task_cannot_escalate_permissions() — `tests/test_chat_report_drafts.py:L338`

## Cross-module dependency leads
- out: `backend/chat_intent.py` (calls)
- out: `tests/test_agent_live_api.py` (imports)
- out: `tests/test_chatbot_browser_acceptance.py` (indirect_call)

## Test leads (verify actual coverage)
- `tests/test_agent_live_api.py`
- `tests/test_chat_report_drafts.py`
- `tests/test_chatbot_browser_acceptance.py`
