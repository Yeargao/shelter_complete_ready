# tests/test_chat_report_drafts.py

Source SHA: `3bdfdf49d63031507517e5c5229d9622a59c1cf6`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_chat_report_drafts.py — `tests/test_chat_report_drafts.py:L1`
- Real HTTP regression for server-owned drafts on an isolated database. — `tests/test_chat_report_drafts.py:L1`
- .query_business_reports() — `tests/test_chat_report_drafts.py:L1015`
- .test_injection_does_not_create_report_draft() — `tests/test_chat_report_drafts.py:L1019`
- .test_negated_report_is_uncertain_and_does_not_create_draft() — `tests/test_chat_report_drafts.py:L1025`
- .test_draft_cancel_and_unconfirmed_write() — `tests/test_chat_report_drafts.py:L1037`
- .test_natural_cancel() — `tests/test_chat_report_drafts.py:L1045`
- .test_cross_tab_supersession_and_idempotency() — `tests/test_chat_report_drafts.py:L1052`
- .test_knowledge_condition_matrix_literal_citations_and_abstention() — `tests/test_chat_report_drafts.py:L106`
- .simultaneous_decisions() — `tests/test_chat_report_drafts.py:L1068`
- call() — `tests/test_chat_report_drafts.py:L1072`
- .test_concurrent_confirmation_single_effect() — `tests/test_chat_report_drafts.py:L1082`
- .test_concurrent_cancel_and_confirm_linearizable() — `tests/test_chat_report_drafts.py:L1094`
- DraftTests — `tests/test_chat_report_drafts.py:L11`
- .test_clinical_version_change_even_same_value() — `tests/test_chat_report_drafts.py:L1110`
- .test_new_intake_invalidates_old_draft() — `tests/test_chat_report_drafts.py:L1118`
- .test_wrong_user_session() — `tests/test_chat_report_drafts.py:L1126`
- .test_reassignment_even_back_to_same_employee() — `tests/test_chat_report_drafts.py:L1133`
- .test_animal_exit() — `tests/test_chat_report_drafts.py:L1142`
- .test_changed_date() — `tests/test_chat_report_drafts.py:L1149`
- .test_expiration() — `tests/test_chat_report_drafts.py:L1156`
- .test_writer_failure_rolls_back() — `tests/test_chat_report_drafts.py:L1164`
- .test_report_sql_failure_receipt_is_masked_and_retry_is_exact() — `tests/test_chat_report_drafts.py:L1177`
- snapshot() — `tests/test_chat_report_drafts.py:L1183`
- .make() — `tests/test_chat_report_drafts.py:L12`
- .test_collecting_then_pending_date() — `tests/test_chat_report_drafts.py:L1223`
- .page_send() — `tests/test_chat_report_drafts.py:L1239`
- .test_page_task_creates_owned_draft() — `tests/test_chat_report_drafts.py:L1243`
- .test_page_task_cannot_escalate_permissions() — `tests/test_chat_report_drafts.py:L1249`
- .test_page_animal_disagreement_requires_clarification() — `tests/test_chat_report_drafts.py:L1255`
- .test_explicit_task_conflicting_unassigned_animal_name() — `tests/test_chat_report_drafts.py:L1262`
- .test_conditional_compound_does_not_create_draft() — `tests/test_chat_report_drafts.py:L1269`
- .test_graph_page_hint_rejects_old_stay_and_conflicting_role() — `tests/test_chat_report_drafts.py:L1276`
- turn() — `tests/test_chat_report_drafts.py:L1279`
- .test_subjectless_context_outcome() — `tests/test_chat_report_drafts.py:L1289`

## Cross-module dependency leads
- in: `backend/main.py` (references)
- out: `backend/chat_agent.py` (calls)
- out: `backend/chat_intent.py` (calls)
- out: `tests/test_agent_live_api.py` (imports)
- out: `tests/test_agent_live_api.py` (indirect_call)
- out: `tests/test_chat_workflows.py` (indirect_call)
- out: `tests/test_chatbot_browser_acceptance.py` (indirect_call)

## Supplemental Python import locations (source leads, not graph edges)
Showing 31 of 31 candidate locations. Verify runtime resolution.
- out: `backend/care_dialogue.py` — import at `tests/test_chat_report_drafts.py:L1732`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L31`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L247`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L983`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L300`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L446`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L834`
- out: `backend/chat_drafts.py` — import at `tests/test_chat_report_drafts.py:L2192`
- out: `backend/chat_extensions.py` — import at `tests/test_chat_report_drafts.py:L249`
- out: `backend/chat_extensions.py` — import at `tests/test_chat_report_drafts.py:L285`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1483`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1599`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1653`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1931`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1981`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2036`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2086`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L609`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L645`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L668`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L728`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L1518`
- out: `backend/chat_workflow_queries.py` — import at `tests/test_chat_report_drafts.py:L1691`
- out: `backend/chat_workflows.py` — import at `tests/test_chat_report_drafts.py:L32`
- out: `backend/chat_workflows.py` — import at `tests/test_chat_report_drafts.py:L248`
- out: `backend/dialogue_state.py` — import at `tests/test_chat_report_drafts.py:L1664`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L2250`
- out: `backend/report_amendment.py` — import at `tests/test_chat_report_drafts.py:L524`
- out: `backend/report_amendment.py` — import at `tests/test_chat_report_drafts.py:L544`
- out: `backend/report_reversal.py` — import at `tests/test_chat_report_drafts.py:L1166`
- out: `tests/test_agent_live_api.py` — import at `tests/test_chat_report_drafts.py:L9`

## Test leads (verify actual coverage)
- `tests/test_agent_live_api.py`
- `tests/test_chat_report_drafts.py`
- `tests/test_chat_workflows.py`
- `tests/test_chatbot_browser_acceptance.py`
