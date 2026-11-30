# tests/test_chat_report_drafts.py

Source SHA: `c6209b2a55b25804d1365dce081abd27840b48b9`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_chat_report_drafts.py — `tests/test_chat_report_drafts.py:L1`
- Real HTTP regression for server-owned drafts on an isolated database. — `tests/test_chat_report_drafts.py:L1`
- .test_semantic_usage_distinguishes_local_mock_and_fallback() — `tests/test_chat_report_drafts.py:L1017`
- .test_injury_event_suggestions_are_role_scoped_and_read_only() — `tests/test_chat_report_drafts.py:L103`
- .test_chat_pool_query_does_not_materialize_tasks() — `tests/test_chat_report_drafts.py:L1054`
- business_rows() — `tests/test_chat_report_drafts.py:L1055`
- .test_chat_placement_reports_formal_rejection_without_write() — `tests/test_chat_report_drafts.py:L1064`
- .test_chat_placement_explains_multiple_formal_blockers() — `tests/test_chat_report_drafts.py:L1074`
- cleanup_shift() — `tests/test_chat_report_drafts.py:L1080`
- .test_instance_graph_answers_using_current_stay_edges() — `tests/test_chat_report_drafts.py:L1095`
- DraftTests — `tests/test_chat_report_drafts.py:L11`
- .test_concurrent_amendment_has_single_effect() — `tests/test_chat_report_drafts.py:L1109`
- apply() — `tests/test_chat_report_drafts.py:L1113`
- .test_amendment_rolls_back_business_data_and_preview_on_failure() — `tests/test_chat_report_drafts.py:L1127`
- state() — `tests/test_chat_report_drafts.py:L1130`
- .test_competing_amendment_keys_apply_only_one_transaction() — `tests/test_chat_report_drafts.py:L1151`
- attempt() — `tests/test_chat_report_drafts.py:L1155`
- .test_status_checks_expiry_without_mutating_draft() — `tests/test_chat_report_drafts.py:L1166`
- .make() — `tests/test_chat_report_drafts.py:L12`
- .test_mixed_observation_with_uncertain_future_is_not_date_query() — `tests/test_chat_report_drafts.py:L126`
- .test_explicit_improvement_without_comparison_is_suggestion_only() — `tests/test_chat_report_drafts.py:L141`
- .test_mixed_observation_without_matching_task_is_not_created() — `tests/test_chat_report_drafts.py:L161`
- .test_mixed_observation_respects_assignment() — `tests/test_chat_report_drafts.py:L168`
- .test_mixed_observation_structured_fallback_is_suggestion_only() — `tests/test_chat_report_drafts.py:L177`
- .action() — `tests/test_chat_report_drafts.py:L18`
- fake() — `tests/test_chat_report_drafts.py:L181`
- .test_structured_semantic_contract_rejects_invalid_selection() — `tests/test_chat_report_drafts.py:L200`
- .status() — `tests/test_chat_report_drafts.py:L22`
- .test_temporal_query_fallback_resolves_literal_relative_date_once() — `tests/test_chat_report_drafts.py:L220`
- fake() — `tests/test_chat_report_drafts.py:L222`
- .test_temporal_comparison_not_fabricated_as_range() — `tests/test_chat_report_drafts.py:L238`
- fake() — `tests/test_chat_report_drafts.py:L239`
- .test_invalid_literal_date_does_not_call_model() — `tests/test_chat_report_drafts.py:L252`
- .no_report() — `tests/test_chat_report_drafts.py:L26`
- .test_temporal_selection_rejects_invented_or_missing_candidates() — `tests/test_chat_report_drafts.py:L260`

## Cross-module dependency leads
- in: `backend/main.py` (references)
- out: `backend/chat_intent.py` (calls)
- out: `tests/test_agent_live_api.py` (imports)
- out: `tests/test_chatbot_browser_acceptance.py` (indirect_call)

## Test leads (verify actual coverage)
- `tests/test_agent_live_api.py`
- `tests/test_chat_report_drafts.py`
- `tests/test_chatbot_browser_acceptance.py`
