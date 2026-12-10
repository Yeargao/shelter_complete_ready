# tests/test_chat_report_drafts.py

Source SHA: `eb511511a94f5172495d20b7950e63d1db3cc78a`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_chat_report_drafts.py — `tests/test_chat_report_drafts.py:L1`
- Real HTTP regression for server-owned drafts on an isolated database. — `tests/test_chat_report_drafts.py:L1`
- .test_selected_task_short_outcome() — `tests/test_chat_report_drafts.py:L1000`
- .test_numbered_outcome_uses_only_current_authorized_task() — `tests/test_chat_report_drafts.py:L1011`
- .test_numbered_outcome_revalidates_reassigned_task() — `tests/test_chat_report_drafts.py:L1022`
- .test_numbered_task_candidates_are_scoped_and_do_not_write() — `tests/test_chat_report_drafts.py:L1030`
- reply() — `tests/test_chat_report_drafts.py:L1033`
- .test_explicit_task_set_never_drops_unresolved_id() — `tests/test_chat_report_drafts.py:L1049`
- snapshot() — `tests/test_chat_report_drafts.py:L1051`
- .test_cgpt38_mixed_observation_preserves_note_and_explicit_confirmation() — `tests/test_chat_report_drafts.py:L107`
- .test_explicit_generated_task_families_never_drop_unresolved_selectors() — `tests/test_chat_report_drafts.py:L1083`
- DraftTests — `tests/test_chat_report_drafts.py:L11`
- snapshot() — `tests/test_chat_report_drafts.py:L1102`
- .test_clarification_development_turn_matrix() — `tests/test_chat_report_drafts.py:L1135`
- snapshot() — `tests/test_chat_report_drafts.py:L1136`
- scenario() — `tests/test_chat_report_drafts.py:L1144`
- .test_versioned_task_menu_refuses_recreated_identity() — `tests/test_chat_report_drafts.py:L1181`
- reply() — `tests/test_chat_report_drafts.py:L1185`
- .test_cgpt38_vague_followup_does_not_infer_postoperative_outcome() — `tests/test_chat_report_drafts.py:L119`
- .make() — `tests/test_chat_report_drafts.py:L12`
- .test_versioned_outcome_slot_rejects_aba_and_legacy_unbound_menu() — `tests/test_chat_report_drafts.py:L1210`
- .test_outcome_selection_version_rechecked_at_actual_draft_writer() — `tests/test_chat_report_drafts.py:L1231`
- pause() — `tests/test_chat_report_drafts.py:L1237`
- propose() — `tests/test_chat_report_drafts.py:L1244`
- .query_business_reports() — `tests/test_chat_report_drafts.py:L1265`
- .test_injection_does_not_create_report_draft() — `tests/test_chat_report_drafts.py:L1269`
- .test_negated_report_is_uncertain_and_does_not_create_draft() — `tests/test_chat_report_drafts.py:L1275`
- .test_draft_cancel_and_unconfirmed_write() — `tests/test_chat_report_drafts.py:L1287`
- .test_natural_cancel() — `tests/test_chat_report_drafts.py:L1295`
- .test_cross_tab_supersession_and_idempotency() — `tests/test_chat_report_drafts.py:L1302`
- .simultaneous_decisions() — `tests/test_chat_report_drafts.py:L1318`
- call() — `tests/test_chat_report_drafts.py:L1322`
- .test_cgpt38_preserves_existing_exact_postoperative_outcome() — `tests/test_chat_report_drafts.py:L133`
- .test_concurrent_confirmation_single_effect() — `tests/test_chat_report_drafts.py:L1332`
- .test_concurrent_cancel_and_confirm_linearizable() — `tests/test_chat_report_drafts.py:L1344`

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
- out: `backend/care_dialogue.py` — import at `tests/test_chat_report_drafts.py:L250`
- out: `backend/care_dialogue.py` — import at `tests/test_chat_report_drafts.py:L2074`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L281`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L497`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L1233`
- out: `backend/care_workflow.py` — import at `tests/test_chat_report_drafts.py:L1654`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L550`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L696`
- out: `backend/chat_agent.py` — import at `tests/test_chat_report_drafts.py:L1084`
- out: `backend/chat_amendment_semantic.py` — import at `tests/test_chat_report_drafts.py:L1655`
- out: `backend/chat_drafts.py` — import at `tests/test_chat_report_drafts.py:L2534`
- out: `backend/chat_extensions.py` — import at `tests/test_chat_report_drafts.py:L499`
- out: `backend/chat_extensions.py` — import at `tests/test_chat_report_drafts.py:L535`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1825`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1941`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L1995`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2273`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2323`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2378`
- out: `backend/chat_intent.py` — import at `tests/test_chat_report_drafts.py:L2428`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L859`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L895`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L918`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L978`
- out: `backend/chat_semantic.py` — import at `tests/test_chat_report_drafts.py:L1860`
- out: `backend/chat_workflow_queries.py` — import at `tests/test_chat_report_drafts.py:L2033`
- out: `backend/chat_workflows.py` — import at `tests/test_chat_report_drafts.py:L282`
- out: `backend/chat_workflows.py` — import at `tests/test_chat_report_drafts.py:L498`
- out: `backend/dialogue_state.py` — import at `tests/test_chat_report_drafts.py:L2006`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L1653`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L1686`
- out: `backend/llm_service.py` — import at `tests/test_chat_report_drafts.py:L2592`

## Test leads (verify actual coverage)
- `tests/nl_development_metrics.py`
- `tests/test_agent_live_api.py`
- `tests/test_chat_report_drafts.py`
- `tests/test_chat_workflows.py`
- `tests/test_local_schedule_control.py`
- `tests/test_resource_schedule_reads.py`
