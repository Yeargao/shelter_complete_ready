# tests/test_chat_report_drafts.py

Source SHA: `51b6fd6dc8751452ac71002c8f9e15fbe9c362be`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_chat_report_drafts.py — `tests/test_chat_report_drafts.py:L1`
- Real HTTP regression for server-owned drafts on an isolated database. — `tests/test_chat_report_drafts.py:L1`
- .test_explicit_task_set_never_drops_unresolved_id() — `tests/test_chat_report_drafts.py:L1014`
- snapshot() — `tests/test_chat_report_drafts.py:L1016`
- .test_cgpt38_mixed_observation_preserves_note_and_explicit_confirmation() — `tests/test_chat_report_drafts.py:L103`
- .test_explicit_generated_task_families_never_drop_unresolved_selectors() — `tests/test_chat_report_drafts.py:L1048`
- snapshot() — `tests/test_chat_report_drafts.py:L1067`
- DraftTests — `tests/test_chat_report_drafts.py:L11`
- .test_clarification_development_turn_matrix() — `tests/test_chat_report_drafts.py:L1100`
- snapshot() — `tests/test_chat_report_drafts.py:L1101`
- scenario() — `tests/test_chat_report_drafts.py:L1109`
- .test_versioned_task_menu_refuses_recreated_identity() — `tests/test_chat_report_drafts.py:L1146`
- .test_cdx_incident_model_only_classifies_local_authorized_observations() — `tests/test_chat_report_drafts.py:L115`
- reply() — `tests/test_chat_report_drafts.py:L1150`
- .test_versioned_outcome_slot_rejects_aba_and_legacy_unbound_menu() — `tests/test_chat_report_drafts.py:L1175`
- fake() — `tests/test_chat_report_drafts.py:L118`
- .test_outcome_selection_version_rechecked_at_actual_draft_writer() — `tests/test_chat_report_drafts.py:L1196`
- .make() — `tests/test_chat_report_drafts.py:L12`
- pause() — `tests/test_chat_report_drafts.py:L1202`
- propose() — `tests/test_chat_report_drafts.py:L1209`
- .query_business_reports() — `tests/test_chat_report_drafts.py:L1230`
- .test_injection_does_not_create_report_draft() — `tests/test_chat_report_drafts.py:L1234`
- .test_negated_report_is_uncertain_and_does_not_create_draft() — `tests/test_chat_report_drafts.py:L1240`
- .test_draft_cancel_and_unconfirmed_write() — `tests/test_chat_report_drafts.py:L1252`
- .test_natural_cancel() — `tests/test_chat_report_drafts.py:L1260`
- .test_cross_tab_supersession_and_idempotency() — `tests/test_chat_report_drafts.py:L1267`
- .simultaneous_decisions() — `tests/test_chat_report_drafts.py:L1283`
- call() — `tests/test_chat_report_drafts.py:L1287`
- .test_concurrent_confirmation_single_effect() — `tests/test_chat_report_drafts.py:L1297`
- .test_concurrent_cancel_and_confirm_linearizable() — `tests/test_chat_report_drafts.py:L1309`
- .test_clinical_version_change_even_same_value() — `tests/test_chat_report_drafts.py:L1325`
- .test_new_intake_invalidates_old_draft() — `tests/test_chat_report_drafts.py:L1333`
- .test_wrong_user_session() — `tests/test_chat_report_drafts.py:L1341`
- .test_reassignment_even_back_to_same_employee() — `tests/test_chat_report_drafts.py:L1348`
- .test_animal_exit() — `tests/test_chat_report_drafts.py:L1357`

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
- out: `backend/care_dialogue.py` — import at `tests/test_chat_report_drafts.py:L215`
- out: `backend/care_dialogue.py` — import at `tests/test_chat_report_drafts.py:L1991`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L246`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L462`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L1198`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L1571`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L515`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L661`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L1049`
- out: `backend/chat_amendment_semantic.py` — import at `tests/test_chat_report_drafts.py:L1572`
- out: `backend/chat_drafts.py` — import at `tests/test_chat_report_drafts.py:L2451`
- out: `backend/chat_extensions.py` — import at `tests/test_chat_report_drafts.py:L464`
- out: `backend/chat_extensions.py` — import at `tests/test_chat_report_drafts.py:L500`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1742`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1858`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1912`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2190`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2240`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2295`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2345`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L824`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L860`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L883`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L943`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L1777`
- out: `backend/chat_workflow_queries.py` — import at `tests/test_chat_report_drafts.py:L1950`
- out: `backend/chat_workflows.py` — import at `tests/test_chat_report_drafts.py:L247`
- out: `backend/chat_workflows.py` — import at `tests/test_chat_report_drafts.py:L463`
- out: `backend/dialogue_state.py` — import at `tests/test_chat_report_drafts.py:L1923`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L1570`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L1603`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L2509`

## Test leads (verify actual coverage)
- `tests/nl_development_metrics.py`
- `tests/test_agent_live_api.py`
- `tests/test_chat_report_drafts.py`
- `tests/test_chat_workflows.py`
- `tests/test_local_schedule_control.py`
- `tests/test_resource_schedule_reads.py`
