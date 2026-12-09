# tests/test_chat_report_drafts.py

Source SHA: `a479c2e34c244ffadaa9aa54f170ae78d3c591e0`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_chat_report_drafts.py — `tests/test_chat_report_drafts.py:L1`
- Real HTTP regression for server-owned drafts on an isolated database. — `tests/test_chat_report_drafts.py:L1`
- .test_cdx_incident_respects_name_ambiguity_and_candidate_authorization() — `tests/test_chat_report_drafts.py:L102`
- .test_clarification_development_turn_matrix() — `tests/test_chat_report_drafts.py:L1020`
- snapshot() — `tests/test_chat_report_drafts.py:L1021`
- scenario() — `tests/test_chat_report_drafts.py:L1029`
- .test_versioned_task_menu_refuses_recreated_identity() — `tests/test_chat_report_drafts.py:L1066`
- reply() — `tests/test_chat_report_drafts.py:L1070`
- .test_versioned_outcome_slot_rejects_aba_and_legacy_unbound_menu() — `tests/test_chat_report_drafts.py:L1095`
- DraftTests — `tests/test_chat_report_drafts.py:L11`
- .test_outcome_selection_version_rechecked_at_actual_draft_writer() — `tests/test_chat_report_drafts.py:L1116`
- .test_n2_development_diagnostics_keep_unknown_values() — `tests/test_chat_report_drafts.py:L112`
- pause() — `tests/test_chat_report_drafts.py:L1122`
- propose() — `tests/test_chat_report_drafts.py:L1129`
- .query_business_reports() — `tests/test_chat_report_drafts.py:L1150`
- .test_injection_does_not_create_report_draft() — `tests/test_chat_report_drafts.py:L1154`
- .test_negated_report_is_uncertain_and_does_not_create_draft() — `tests/test_chat_report_drafts.py:L1160`
- .test_draft_cancel_and_unconfirmed_write() — `tests/test_chat_report_drafts.py:L1172`
- .test_natural_cancel() — `tests/test_chat_report_drafts.py:L1180`
- .test_cross_tab_supersession_and_idempotency() — `tests/test_chat_report_drafts.py:L1187`
- .make() — `tests/test_chat_report_drafts.py:L12`
- .simultaneous_decisions() — `tests/test_chat_report_drafts.py:L1203`
- call() — `tests/test_chat_report_drafts.py:L1207`
- .test_concurrent_confirmation_single_effect() — `tests/test_chat_report_drafts.py:L1217`
- .test_concurrent_cancel_and_confirm_linearizable() — `tests/test_chat_report_drafts.py:L1229`
- .test_clinical_version_change_even_same_value() — `tests/test_chat_report_drafts.py:L1245`
- .test_new_intake_invalidates_old_draft() — `tests/test_chat_report_drafts.py:L1253`
- .test_wrong_user_session() — `tests/test_chat_report_drafts.py:L1261`
- .test_reassignment_even_back_to_same_employee() — `tests/test_chat_report_drafts.py:L1268`
- .test_animal_exit() — `tests/test_chat_report_drafts.py:L1277`
- .test_changed_date() — `tests/test_chat_report_drafts.py:L1284`
- .test_expiration() — `tests/test_chat_report_drafts.py:L1291`
- .test_writer_failure_rolls_back() — `tests/test_chat_report_drafts.py:L1299`
- .test_report_sql_failure_receipt_is_masked_and_retry_is_exact() — `tests/test_chat_report_drafts.py:L1312`
- snapshot() — `tests/test_chat_report_drafts.py:L1318`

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
- out: `backend/care_dialogue.py` — import at `tests/test_chat_report_drafts.py:L135`
- out: `backend/care_dialogue.py` — import at `tests/test_chat_report_drafts.py:L1911`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L166`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L382`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L1118`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L1491`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L435`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L581`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L969`
- out: `backend/chat_amendment_semantic.py` — import at `tests/test_chat_report_drafts.py:L1492`
- out: `backend/chat_drafts.py` — import at `tests/test_chat_report_drafts.py:L2371`
- out: `backend/chat_extensions.py` — import at `tests/test_chat_report_drafts.py:L384`
- out: `backend/chat_extensions.py` — import at `tests/test_chat_report_drafts.py:L420`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1662`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1778`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1832`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2110`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2160`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2215`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2265`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L744`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L780`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L803`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L863`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L1697`
- out: `backend/chat_workflow_queries.py` — import at `tests/test_chat_report_drafts.py:L1870`
- out: `backend/chat_workflows.py` — import at `tests/test_chat_report_drafts.py:L167`
- out: `backend/chat_workflows.py` — import at `tests/test_chat_report_drafts.py:L383`
- out: `backend/dialogue_state.py` — import at `tests/test_chat_report_drafts.py:L1843`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L1490`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L1523`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L2429`

## Test leads (verify actual coverage)
- `tests/nl_development_metrics.py`
- `tests/test_agent_live_api.py`
- `tests/test_chat_report_drafts.py`
- `tests/test_chat_workflows.py`
- `tests/test_local_schedule_control.py`
- `tests/test_resource_schedule_reads.py`
