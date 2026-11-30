# tests/test_chat_report_drafts.py

Source SHA: `c710c918b56f46b05f8d909e3adca15bd1d4bfcb`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_chat_report_drafts.py — `tests/test_chat_report_drafts.py:L1`
- Real HTTP regression for server-owned drafts on an isolated database. — `tests/test_chat_report_drafts.py:L1`
- .test_chat_pool_query_does_not_materialize_tasks() — `tests/test_chat_report_drafts.py:L1015`
- business_rows() — `tests/test_chat_report_drafts.py:L1016`
- .test_explicit_improvement_without_comparison_is_suggestion_only() — `tests/test_chat_report_drafts.py:L102`
- .test_chat_placement_reports_formal_rejection_without_write() — `tests/test_chat_report_drafts.py:L1025`
- .test_chat_placement_explains_multiple_formal_blockers() — `tests/test_chat_report_drafts.py:L1035`
- cleanup_shift() — `tests/test_chat_report_drafts.py:L1041`
- .test_instance_graph_answers_using_current_stay_edges() — `tests/test_chat_report_drafts.py:L1056`
- .test_concurrent_amendment_has_single_effect() — `tests/test_chat_report_drafts.py:L1070`
- apply() — `tests/test_chat_report_drafts.py:L1074`
- .test_amendment_rolls_back_business_data_and_preview_on_failure() — `tests/test_chat_report_drafts.py:L1088`
- state() — `tests/test_chat_report_drafts.py:L1091`
- DraftTests — `tests/test_chat_report_drafts.py:L11`
- .test_competing_amendment_keys_apply_only_one_transaction() — `tests/test_chat_report_drafts.py:L1112`
- attempt() — `tests/test_chat_report_drafts.py:L1116`
- .test_status_checks_expiry_without_mutating_draft() — `tests/test_chat_report_drafts.py:L1127`
- .make() — `tests/test_chat_report_drafts.py:L12`
- .test_mixed_observation_without_matching_task_is_not_created() — `tests/test_chat_report_drafts.py:L122`
- .test_mixed_observation_respects_assignment() — `tests/test_chat_report_drafts.py:L129`
- .test_mixed_observation_structured_fallback_is_suggestion_only() — `tests/test_chat_report_drafts.py:L138`
- fake() — `tests/test_chat_report_drafts.py:L142`
- .test_structured_semantic_contract_rejects_invalid_selection() — `tests/test_chat_report_drafts.py:L161`
- .action() — `tests/test_chat_report_drafts.py:L18`
- .test_temporal_query_fallback_resolves_literal_relative_date_once() — `tests/test_chat_report_drafts.py:L181`
- fake() — `tests/test_chat_report_drafts.py:L183`
- .test_temporal_comparison_not_fabricated_as_range() — `tests/test_chat_report_drafts.py:L199`
- fake() — `tests/test_chat_report_drafts.py:L200`
- .test_invalid_literal_date_does_not_call_model() — `tests/test_chat_report_drafts.py:L213`
- .status() — `tests/test_chat_report_drafts.py:L22`
- .test_temporal_selection_rejects_invented_or_missing_candidates() — `tests/test_chat_report_drafts.py:L221`
- .test_selected_task_short_outcome() — `tests/test_chat_report_drafts.py:L244`
- .test_numbered_outcome_uses_only_current_authorized_task() — `tests/test_chat_report_drafts.py:L254`
- .no_report() — `tests/test_chat_report_drafts.py:L26`
- .test_numbered_outcome_revalidates_reassigned_task() — `tests/test_chat_report_drafts.py:L265`

## Cross-module dependency leads
- out: `backend/chat_intent.py` (calls)
- out: `tests/test_agent_live_api.py` (imports)
- out: `tests/test_chatbot_browser_acceptance.py` (indirect_call)

## Test leads (verify actual coverage)
- `tests/test_agent_live_api.py`
- `tests/test_chat_report_drafts.py`
- `tests/test_chatbot_browser_acceptance.py`
