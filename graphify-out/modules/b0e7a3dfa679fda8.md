# tests/test_chat_report_drafts.py

Source SHA: `ea19178acd6cccd81bc1c13c8dc9843b4c73fa03`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_chat_report_drafts.py — `tests/test_chat_report_drafts.py:L1`
- Real HTTP regression for server-owned drafts on an isolated database. — `tests/test_chat_report_drafts.py:L1`
- .test_numbered_outcome_revalidates_reassigned_task() — `tests/test_chat_report_drafts.py:L1004`
- .test_numbered_task_candidates_are_scoped_and_do_not_write() — `tests/test_chat_report_drafts.py:L1012`
- reply() — `tests/test_chat_report_drafts.py:L1015`
- .test_cgpt38_mixed_observation_preserves_note_and_explicit_confirmation() — `tests/test_chat_report_drafts.py:L103`
- .test_explicit_task_set_never_drops_unresolved_id() — `tests/test_chat_report_drafts.py:L1031`
- snapshot() — `tests/test_chat_report_drafts.py:L1033`
- .test_explicit_generated_task_families_never_drop_unresolved_selectors() — `tests/test_chat_report_drafts.py:L1065`
- snapshot() — `tests/test_chat_report_drafts.py:L1084`
- DraftTests — `tests/test_chat_report_drafts.py:L11`
- .test_clarification_development_turn_matrix() — `tests/test_chat_report_drafts.py:L1117`
- snapshot() — `tests/test_chat_report_drafts.py:L1118`
- scenario() — `tests/test_chat_report_drafts.py:L1126`
- .test_cgpt38_preserves_existing_exact_postoperative_outcome() — `tests/test_chat_report_drafts.py:L115`
- .test_versioned_task_menu_refuses_recreated_identity() — `tests/test_chat_report_drafts.py:L1163`
- reply() — `tests/test_chat_report_drafts.py:L1167`
- .test_versioned_outcome_slot_rejects_aba_and_legacy_unbound_menu() — `tests/test_chat_report_drafts.py:L1192`
- .make() — `tests/test_chat_report_drafts.py:L12`
- .test_outcome_selection_version_rechecked_at_actual_draft_writer() — `tests/test_chat_report_drafts.py:L1213`
- pause() — `tests/test_chat_report_drafts.py:L1219`
- propose() — `tests/test_chat_report_drafts.py:L1226`
- .query_business_reports() — `tests/test_chat_report_drafts.py:L1247`
- .test_injection_does_not_create_report_draft() — `tests/test_chat_report_drafts.py:L1251`
- .test_negated_report_is_uncertain_and_does_not_create_draft() — `tests/test_chat_report_drafts.py:L1257`
- .test_draft_cancel_and_unconfirmed_write() — `tests/test_chat_report_drafts.py:L1269`
- .test_natural_cancel() — `tests/test_chat_report_drafts.py:L1277`
- .test_cross_tab_supersession_and_idempotency() — `tests/test_chat_report_drafts.py:L1284`
- .simultaneous_decisions() — `tests/test_chat_report_drafts.py:L1300`
- call() — `tests/test_chat_report_drafts.py:L1304`
- .test_concurrent_confirmation_single_effect() — `tests/test_chat_report_drafts.py:L1314`
- .test_cdx_incident_model_only_classifies_local_authorized_observations() — `tests/test_chat_report_drafts.py:L132`
- .test_concurrent_cancel_and_confirm_linearizable() — `tests/test_chat_report_drafts.py:L1326`
- .test_clinical_version_change_even_same_value() — `tests/test_chat_report_drafts.py:L1342`
- fake() — `tests/test_chat_report_drafts.py:L135`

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
- out: `backend/care_dialogue.py` — import at `tests/test_chat_report_drafts.py:L232`
- out: `backend/care_dialogue.py` — import at `tests/test_chat_report_drafts.py:L2008`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L263`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L479`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L1215`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L1588`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L532`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L678`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L1066`
- out: `backend/chat_amendment_semantic.py` — import at `tests/test_chat_report_drafts.py:L1589`
- out: `backend/chat_drafts.py` — import at `tests/test_chat_report_drafts.py:L2468`
- out: `backend/chat_extensions.py` — import at `tests/test_chat_report_drafts.py:L481`
- out: `backend/chat_extensions.py` — import at `tests/test_chat_report_drafts.py:L517`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1759`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1875`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1929`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2207`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2257`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2312`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2362`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L841`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L877`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L900`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L960`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L1794`
- out: `backend/chat_workflow_queries.py` — import at `tests/test_chat_report_drafts.py:L1967`
- out: `backend/chat_workflows.py` — import at `tests/test_chat_report_drafts.py:L264`
- out: `backend/chat_workflows.py` — import at `tests/test_chat_report_drafts.py:L480`
- out: `backend/dialogue_state.py` — import at `tests/test_chat_report_drafts.py:L1940`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L1587`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L1620`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L2526`

## Test leads (verify actual coverage)
- `tests/nl_development_metrics.py`
- `tests/test_agent_live_api.py`
- `tests/test_chat_report_drafts.py`
- `tests/test_chat_workflows.py`
- `tests/test_local_schedule_control.py`
- `tests/test_resource_schedule_reads.py`
