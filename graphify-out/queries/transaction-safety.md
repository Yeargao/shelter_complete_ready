# transaction-safety

Source SHA: `ada0488922e1fe36f397e9e51c71eba0a19a04e5`

Matched 78 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- Idempotent, additive SQLite migration. Run against backend/showcase.sqlite3.… — `backend/migrations/20261115_daily_schedule.py:L1`
- care_dialogue_cases.py — `backend/care_dialogue_cases.py:L1`
- care_workflow_cases.py — `backend/care_workflow_cases.py:L1`
- chat_drafts.py — `backend/chat_drafts.py:L1`
- report_reversal.py — `backend/report_reversal.py:L1`
- reset_showcase_tasks.py — `backend/tools/reset_showcase_tasks.py:L1`
- weekly_schema.py — `backend/weekly_schema.py:L1`
- Optional AI tools; no dependency on the shelter's forecasting models. — `backend/ai_tools.py:L1`
- forecast() — `backend/main.py:L401`
- needs_forecast() — `backend/main.py:L444`
- dashboard_forecast() — `backend/occupancy_dashboard.py:L41`
- Dashboard-only forecast adapter. Does not change resource or Stage 2 APIs.… — `backend/occupancy_dashboard.py:L1`
- resource_forecast() — `backend/stage2_service.py:L305`
- SharedMigrationTests — `backend/test_chat_agent.py:L42`
- .test_fresh_and_repeated_migration_preserve_data() — `backend/test_chat_agent.py:L55`
- .test_legacy_agent_migration_is_atomic_and_retryable() — `backend/test_chat_agent.py:L86`
- ensure_weekly_schema() — `backend/weekly_schedule.py:L1351`
- Forecast — `frontend/src/types/index.ts:L49`
- ForecastPoint — `frontend/src/types/index.ts:L42`
- run_case() — `tests/run_hybrid_scenarios.py:L258`
- run_case() — `tests/run_natural_language_candidate.py:L84`
- setup_case() — `tests/run_natural_language_candidate.py:L48`
- .test_all_active_animals_get_conditioned_30_day_forecast() — `tests/test_resource_coverage.py:L16`
- .test_migration_upgrades_legacy_vaccination_table() — `tests/test_schedule.py:L45`
- .test_forecast_uses_database_and_real_metrics() — `tests/test_stage2_integration.py:L27`
- .test_generation_independent_completion_and_migration() — `tests/test_weekly_schedule.py:L111`
- Held-out authored conversations; not imported by runtime intent recognition.… — `backend/care_dialogue_cases.py:L1`
- cancel_session() — `backend/chat_drafts.py:L163`
- clinical_hash() — `backend/chat_drafts.py:L75`
- confirm() — `backend/chat_drafts.py:L175`
- dump() — `backend/chat_drafts.py:L24`
- live_status() — `backend/chat_drafts.py:L114`
- load() — `backend/chat_drafts.py:L97`
- migrate() — `backend/chat_drafts.py:L27`
- now() — `backend/chat_drafts.py:L21`

## Edges
- Held-out authored conversations; not imported by runtime intent recognition.… → care_dialogue_cases.py (rationale_for; EXTRACTED)
- chat_drafts.py → cancel_session() (contains; EXTRACTED)
- chat_drafts.py → clinical_hash() (contains; EXTRACTED)
- chat_drafts.py → confirm() (contains; EXTRACTED)
- chat_drafts.py → dump() (contains; EXTRACTED)
- chat_drafts.py → live_status() (contains; EXTRACTED)
- chat_drafts.py → load() (contains; EXTRACTED)
- chat_drafts.py → migrate() (contains; EXTRACTED)
- chat_drafts.py → now() (contains; EXTRACTED)
- chat_drafts.py → report_reversal.py (imports; EXTRACTED)
- clinical_hash() → dump() (indirect_call; INFERRED)
- confirm() → live_status() (calls; EXTRACTED)
- live_status() → clinical_hash() (calls; EXTRACTED)
- live_status() → now() (calls; EXTRACTED)
- needs_forecast() → forecast() (calls; EXTRACTED)
- needs_forecast() → resource_forecast() (calls; EXTRACTED)
- SharedMigrationTests → .test_fresh_and_repeated_migration_preserve_data() (method; EXTRACTED)
- SharedMigrationTests → .test_legacy_agent_migration_is_atomic_and_retryable() (method; EXTRACTED)
- weekly_schema.py → chat_drafts.py (imports; EXTRACTED)
- weekly_schema.py → report_reversal.py (imports; EXTRACTED)
- run_case() → setup_case() (calls; EXTRACTED)
- .test_all_active_animals_get_conditioned_30_day_forecast() → resource_forecast() (calls; INFERRED)
- .test_forecast_uses_database_and_real_metrics() → resource_forecast() (calls; INFERRED)
- agent_evaluation.py → weekly_schema.py (imports_from; EXTRACTED)
- Optional AI tools; no dependency on the shelter's forecasting models. → ai_tools.py (rationale_for; EXTRACTED)
- chat_agent.py → chat_drafts.py (imports; EXTRACTED)
- chat_agent.py → report_reversal.py (imports; EXTRACTED)
- cancel_reports() → cancel_session() (calls; EXTRACTED)
- chat() → cancel_session() (calls; EXTRACTED)
- chat() → live_status() (calls; EXTRACTED)
- report_draft() → confirm() (calls; EXTRACTED)
- report_draft() → load() (calls; EXTRACTED)
- chat_drafts.py → care_workflow.py (imports; EXTRACTED)
- chat_drafts.py → Payload (contains; EXTRACTED)
- chat_drafts.py → prepare() (contains; EXTRACTED)
- chat_drafts.py → statuses() (contains; EXTRACTED)
- chat_drafts.py → task() (contains; EXTRACTED)
- chat_drafts.py → transition() (contains; EXTRACTED)
- chat_drafts.py → validate_payload() (contains; EXTRACTED)
- chat_drafts.py → datetime (imports_from; EXTRACTED)
