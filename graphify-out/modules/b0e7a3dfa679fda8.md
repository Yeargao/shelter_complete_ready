# tests/test_chat_report_drafts.py

Source SHA: `708255be18e2472fea2a2ac585b4efb4a3c686ca`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_chat_report_drafts.py — `tests/test_chat_report_drafts.py:L1`
- Real HTTP regression for server-owned drafts on an isolated database. — `tests/test_chat_report_drafts.py:L1`
- .test_cdx_incident_correction_query_and_cancel_preserve_confirmation_boundary() — `tests/test_chat_report_drafts.py:L100`
- snapshot() — `tests/test_chat_report_drafts.py:L1001`
- .test_clarification_development_turn_matrix() — `tests/test_chat_report_drafts.py:L1034`
- snapshot() — `tests/test_chat_report_drafts.py:L1035`
- scenario() — `tests/test_chat_report_drafts.py:L1043`
- .test_versioned_task_menu_refuses_recreated_identity() — `tests/test_chat_report_drafts.py:L1080`
- reply() — `tests/test_chat_report_drafts.py:L1084`
- DraftTests — `tests/test_chat_report_drafts.py:L11`
- .test_versioned_outcome_slot_rejects_aba_and_legacy_unbound_menu() — `tests/test_chat_report_drafts.py:L1109`
- .test_outcome_selection_version_rechecked_at_actual_draft_writer() — `tests/test_chat_report_drafts.py:L1130`
- pause() — `tests/test_chat_report_drafts.py:L1136`
- propose() — `tests/test_chat_report_drafts.py:L1143`
- .test_cdx_incident_respects_name_ambiguity_and_candidate_authorization() — `tests/test_chat_report_drafts.py:L116`
- .query_business_reports() — `tests/test_chat_report_drafts.py:L1164`
- .test_injection_does_not_create_report_draft() — `tests/test_chat_report_drafts.py:L1168`
- .test_negated_report_is_uncertain_and_does_not_create_draft() — `tests/test_chat_report_drafts.py:L1174`
- .test_draft_cancel_and_unconfirmed_write() — `tests/test_chat_report_drafts.py:L1186`
- .test_natural_cancel() — `tests/test_chat_report_drafts.py:L1194`
- .make() — `tests/test_chat_report_drafts.py:L12`
- .test_cross_tab_supersession_and_idempotency() — `tests/test_chat_report_drafts.py:L1201`
- .simultaneous_decisions() — `tests/test_chat_report_drafts.py:L1217`
- call() — `tests/test_chat_report_drafts.py:L1221`
- .test_concurrent_confirmation_single_effect() — `tests/test_chat_report_drafts.py:L1231`
- .test_concurrent_cancel_and_confirm_linearizable() — `tests/test_chat_report_drafts.py:L1243`
- .test_clinical_version_change_even_same_value() — `tests/test_chat_report_drafts.py:L1259`
- .test_n2_development_diagnostics_keep_unknown_values() — `tests/test_chat_report_drafts.py:L126`
- .test_new_intake_invalidates_old_draft() — `tests/test_chat_report_drafts.py:L1267`
- .test_wrong_user_session() — `tests/test_chat_report_drafts.py:L1275`
- .test_reassignment_even_back_to_same_employee() — `tests/test_chat_report_drafts.py:L1282`
- .test_animal_exit() — `tests/test_chat_report_drafts.py:L1291`
- .test_changed_date() — `tests/test_chat_report_drafts.py:L1298`
- .test_expiration() — `tests/test_chat_report_drafts.py:L1305`
- .test_writer_failure_rolls_back() — `tests/test_chat_report_drafts.py:L1313`

## Cross-module dependency leads
- out: `backend/chat_agent.py` (calls)
- out: `backend/chat_intent.py` (calls)
- out: `tests/nl_development_metrics.py` (calls)
- out: `tests/nl_development_metrics.py` (imports)
- out: `tests/test_agent_live_api.py` (imports)
- out: `tests/test_chat_workflows.py` (indirect_call)
- out: `tests/test_local_schedule_control.py` (calls)
- out: `tests/test_resource_schedule_reads.py` (calls)

## Supplemental Python import locations (source leads, not graph edges)
Showing 32 of 37 candidate locations. Verify runtime resolution.
- out: `backend/care_dialogue.py` — import at `tests/test_chat_report_drafts.py:L149`
- out: `backend/care_dialogue.py` — import at `tests/test_chat_report_drafts.py:L1925`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L180`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L396`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L1132`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L1505`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L449`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L595`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L983`
- out: `backend/chat_amendment_semantic.py` — import at `tests/test_chat_report_drafts.py:L1506`
- out: `backend/chat_drafts.py` — import at `tests/test_chat_report_drafts.py:L2385`
- out: `backend/chat_extensions.py` — import at `tests/test_chat_report_drafts.py:L398`
- out: `backend/chat_extensions.py` — import at `tests/test_chat_report_drafts.py:L434`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1676`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1792`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1846`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2124`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2174`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2229`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2279`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L758`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L794`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L817`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L877`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L1711`
- out: `backend/chat_workflow_queries.py` — import at `tests/test_chat_report_drafts.py:L1884`
- out: `backend/chat_workflows.py` — import at `tests/test_chat_report_drafts.py:L181`
- out: `backend/chat_workflows.py` — import at `tests/test_chat_report_drafts.py:L397`
- out: `backend/dialogue_state.py` — import at `tests/test_chat_report_drafts.py:L1857`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L1504`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L1537`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L2443`

## Test leads (verify actual coverage)
- `tests/nl_development_metrics.py`
- `tests/test_agent_live_api.py`
- `tests/test_chat_report_drafts.py`
- `tests/test_chat_workflows.py`
- `tests/test_local_schedule_control.py`
- `tests/test_resource_schedule_reads.py`
