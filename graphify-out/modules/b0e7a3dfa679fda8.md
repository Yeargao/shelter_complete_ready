# tests/test_chat_report_drafts.py

Source SHA: `f7bc3da93c3ccbe94fff211f124b692a3480e47c`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_chat_report_drafts.py — `tests/test_chat_report_drafts.py:L1`
- Real HTTP regression for server-owned drafts on an isolated database. — `tests/test_chat_report_drafts.py:L1`
- .test_versioned_outcome_slot_rejects_aba_and_legacy_unbound_menu() — `tests/test_chat_report_drafts.py:L1013`
- .test_outcome_selection_version_rechecked_at_actual_draft_writer() — `tests/test_chat_report_drafts.py:L1034`
- pause() — `tests/test_chat_report_drafts.py:L1040`
- propose() — `tests/test_chat_report_drafts.py:L1047`
- .query_business_reports() — `tests/test_chat_report_drafts.py:L1068`
- .test_injection_does_not_create_report_draft() — `tests/test_chat_report_drafts.py:L1072`
- .test_negated_report_is_uncertain_and_does_not_create_draft() — `tests/test_chat_report_drafts.py:L1078`
- .test_draft_cancel_and_unconfirmed_write() — `tests/test_chat_report_drafts.py:L1090`
- .test_natural_cancel() — `tests/test_chat_report_drafts.py:L1098`
- DraftTests — `tests/test_chat_report_drafts.py:L11`
- .test_cross_tab_supersession_and_idempotency() — `tests/test_chat_report_drafts.py:L1105`
- .simultaneous_decisions() — `tests/test_chat_report_drafts.py:L1121`
- call() — `tests/test_chat_report_drafts.py:L1125`
- .test_concurrent_confirmation_single_effect() — `tests/test_chat_report_drafts.py:L1135`
- .test_concurrent_cancel_and_confirm_linearizable() — `tests/test_chat_report_drafts.py:L1147`
- .test_clinical_version_change_even_same_value() — `tests/test_chat_report_drafts.py:L1163`
- .test_new_intake_invalidates_old_draft() — `tests/test_chat_report_drafts.py:L1171`
- .test_wrong_user_session() — `tests/test_chat_report_drafts.py:L1179`
- .test_reassignment_even_back_to_same_employee() — `tests/test_chat_report_drafts.py:L1186`
- .test_animal_exit() — `tests/test_chat_report_drafts.py:L1195`
- .make() — `tests/test_chat_report_drafts.py:L12`
- .test_changed_date() — `tests/test_chat_report_drafts.py:L1202`
- .test_expiration() — `tests/test_chat_report_drafts.py:L1209`
- .test_writer_failure_rolls_back() — `tests/test_chat_report_drafts.py:L1217`
- .test_report_sql_failure_receipt_is_masked_and_retry_is_exact() — `tests/test_chat_report_drafts.py:L1230`
- snapshot() — `tests/test_chat_report_drafts.py:L1236`
- .test_knowledge_literal_development_expectations() — `tests/test_chat_report_drafts.py:L126`
- .test_collecting_then_pending_date() — `tests/test_chat_report_drafts.py:L1276`
- .page_send() — `tests/test_chat_report_drafts.py:L1292`
- .test_page_task_creates_owned_draft() — `tests/test_chat_report_drafts.py:L1296`
- .test_page_task_cannot_escalate_permissions() — `tests/test_chat_report_drafts.py:L1302`
- .test_page_animal_disagreement_requires_clarification() — `tests/test_chat_report_drafts.py:L1308`
- .test_explicit_task_conflicting_unassigned_animal_name() — `tests/test_chat_report_drafts.py:L1315`

## Cross-module dependency leads
- in: `backend/adoption_routes.py` (references)
- in: `backend/main.py` (references)
- out: `backend/chat_agent.py` (calls)
- out: `backend/chat_intent.py` (calls)
- out: `tests/nl_development_metrics.py` (calls)
- out: `tests/nl_development_metrics.py` (imports)
- out: `tests/test_agent_live_api.py` (imports)
- out: `tests/test_chat_workflows.py` (indirect_call)
- out: `tests/test_chatbot_browser_acceptance.py` (indirect_call)
- out: `tests/test_local_schedule_control.py` (calls)

## Supplemental Python import locations (source leads, not graph edges)
Showing 32 of 33 candidate locations. Verify runtime resolution.
- out: `backend/care_dialogue.py` — import at `tests/test_chat_report_drafts.py:L53`
- out: `backend/care_dialogue.py` — import at `tests/test_chat_report_drafts.py:L1785`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L84`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L300`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L1036`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L353`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L499`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L887`
- out: `backend/chat_drafts.py` — import at `tests/test_chat_report_drafts.py:L2245`
- out: `backend/chat_extensions.py` — import at `tests/test_chat_report_drafts.py:L302`
- out: `backend/chat_extensions.py` — import at `tests/test_chat_report_drafts.py:L338`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1536`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1652`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1706`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1984`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2034`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2089`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2139`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L662`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L698`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L721`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L781`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L1571`
- out: `backend/chat_workflow_queries.py` — import at `tests/test_chat_report_drafts.py:L1744`
- out: `backend/chat_workflows.py` — import at `tests/test_chat_report_drafts.py:L85`
- out: `backend/chat_workflows.py` — import at `tests/test_chat_report_drafts.py:L301`
- out: `backend/dialogue_state.py` — import at `tests/test_chat_report_drafts.py:L1717`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L2303`
- out: `backend/report_amendment.py` — import at `tests/test_chat_report_drafts.py:L577`
- out: `backend/report_amendment.py` — import at `tests/test_chat_report_drafts.py:L597`
- out: `backend/report_reversal.py` — import at `tests/test_chat_report_drafts.py:L1219`
- out: `tests/nl_development_metrics.py` — import at `tests/test_chat_report_drafts.py:L31`

## Test leads (verify actual coverage)
- `tests/nl_development_metrics.py`
- `tests/test_agent_live_api.py`
- `tests/test_chat_report_drafts.py`
- `tests/test_chat_workflows.py`
- `tests/test_chatbot_browser_acceptance.py`
- `tests/test_local_schedule_control.py`
