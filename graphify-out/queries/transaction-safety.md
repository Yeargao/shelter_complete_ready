# transaction-safety

Source SHA: `de0bdd3d9532f0101a401b7b38bc188e399a5374`

Matched 109 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- Idempotent, additive SQLite migration. Run against backend/showcase.sqlite3.… — `backend/migrations/20261115_daily_schedule.py:L1`
- care_dialogue_cases.py — `backend/care_dialogue_cases.py:L1`
- care_workflow_cases.py — `backend/care_workflow_cases.py:L1`
- cascade_compensation.py — `backend/cascade_compensation.py:L1`
- chat_drafts.py — `backend/chat_drafts.py:L1`
- Server-only clarification binding; task version is a tombstone CAS. — `backend/chat_drafts.py:L77`
- report_reversal.py — `backend/report_reversal.py:L1`
- weekly_schema.py — `backend/weekly_schema.py:L1`
- Optional AI tools; no dependency on the shelter's forecasting models. — `backend/ai_tools.py:L1`
- One-time immutable migration evidence for legacy care and schedule rows.… — `backend/historical_recovery.py:L1`
- SharedMigrationTests — `backend/test_chat_agent.py:L46`
- .test_fresh_and_repeated_migration_preserve_data() — `backend/test_chat_agent.py:L59`
- .test_legacy_agent_migration_is_atomic_and_retryable() — `backend/test_chat_agent.py:L90`
- ensure_weekly_schema() — `backend/weekly_schedule.py:L2347`
- P17 read-only migration analysis. The current document gate retains authority. — `scripts/document_governance.py:L1`
- Compare only annotated case-level keys. Role denial has a separate scope. — `tests/nl_development_metrics.py:L101`
- run_case() — `tests/run_hybrid_scenarios.py:L306`
- run_case() — `tests/run_natural_language_candidate.py:L85`
- setup_case() — `tests/run_natural_language_candidate.py:L49`
- .test_t12_t24_migration_rollback_preserves_legacy_bytes() — `tests/test_document_governance.py:L215`
- Shadow migration fixtures. Reviewer identities and platform decisions here are… — `tests/test_document_governance.py:L1`
- .test_stay_migration_idempotent_and_rollback() — `tests/test_recovery_v3.py:L48`
- .test_cascade_and_requires_every_source() — `tests/test_recovery_v4.py:L208`
- .test_cascade_cross_animal_rejected() — `tests/test_recovery_v4.py:L217`
- .test_cascade_cycle_rejected() — `tests/test_recovery_v4.py:L213`
- .test_cascade_independent_clinical_source_retained() — `tests/test_recovery_v4.py:L229`
- .test_cascade_keeps_other_or_source() — `tests/test_recovery_v4.py:L203`
- .test_cascade_multilevel_and_atomic_writer() — `tests/test_recovery_v4.py:L187`
- .test_cascade_new_manual_source_retained() — `tests/test_recovery_v4.py:L225`
- .test_cascade_preserves_started_and_its_children() — `tests/test_recovery_v4.py:L199`
- .test_cascade_rollback_all_rows_notifications_and_journal() — `tests/test_recovery_v4.py:L233`
- .test_cascade_stale_instance_fails_closed() — `tests/test_recovery_v4.py:L221`
- .test_projection_no_changes_on_verify_and_migration() — `tests/test_recovery_v4.py:L170`
- Historical migration evidence and clinical scope regression tests. — `tests/test_recovery_v9.py:L1`
- .test_legacy_migration_no_fabricated_stay_or_actor() — `tests/test_report_history.py:L55`

## Edges
- chat_drafts.py → report_reversal.py (imports; EXTRACTED)
- SharedMigrationTests → .test_fresh_and_repeated_migration_preserve_data() (method; EXTRACTED)
- SharedMigrationTests → .test_legacy_agent_migration_is_atomic_and_retryable() (method; EXTRACTED)
- weekly_schema.py → chat_drafts.py (imports; EXTRACTED)
- weekly_schema.py → report_reversal.py (imports; EXTRACTED)
- run_case() → setup_case() (calls; EXTRACTED)
- agent_evaluation.py → weekly_schema.py (imports_from; EXTRACTED)
- Optional AI tools; no dependency on the shelter's forecasting models. → ai_tools.py (rationale_for; EXTRACTED)
- Held-out authored conversations; not imported by runtime intent recognition.… → care_dialogue_cases.py (rationale_for; EXTRACTED)
- care_recovery.py → cascade_compensation.py (imports; EXTRACTED)
- cascade_compensation.py → _availability() (contains; EXTRACTED)
- cascade_compensation.py → _current() (contains; EXTRACTED)
- cascade_compensation.py → _exists() (contains; EXTRACTED)
- cascade_compensation.py → expand() (contains; EXTRACTED)
- cascade_compensation.py → _instance() (contains; EXTRACTED)
- cascade_compensation.py → _manual_or_report() (contains; EXTRACTED)
- cascade_compensation.py → migrate() (contains; EXTRACTED)
- cascade_compensation.py → _order() (contains; EXTRACTED)
- cascade_compensation.py → register() (contains; EXTRACTED)
- cascade_compensation.py → _rules() (contains; EXTRACTED)
- cascade_compensation.py → _supported() (contains; EXTRACTED)
- cascade_compensation.py → stay_scope.py (imports; EXTRACTED)
- cascade_compensation.py → task_journal.py (imports; EXTRACTED)
- cascade_compensation.py → collections (imports_from; EXTRACTED)
- cascade_compensation.py → json (imports; EXTRACTED)
- Existence prerequisites for *planned* tasks, distinct from report causality.… → cascade_compensation.py (rationale_for; EXTRACTED)
- chat_agent.py → chat_drafts.py (imports; EXTRACTED)
- chat_agent.py → report_reversal.py (imports; EXTRACTED)
- chat_drafts.py → care_workflow.py (imports; EXTRACTED)
- chat_drafts.py → cancel_session() (contains; EXTRACTED)
- chat_drafts.py → clinical_hash() (contains; EXTRACTED)
- chat_drafts.py → confirm() (contains; EXTRACTED)
- chat_drafts.py → dump() (contains; EXTRACTED)
- chat_drafts.py → live_status() (contains; EXTRACTED)
- chat_drafts.py → load() (contains; EXTRACTED)
- chat_drafts.py → migrate() (contains; EXTRACTED)
- chat_drafts.py → now() (contains; EXTRACTED)
- chat_drafts.py → Payload (contains; EXTRACTED)
- chat_drafts.py → prepare() (contains; EXTRACTED)
- chat_drafts.py → selected_task() (contains; EXTRACTED)
