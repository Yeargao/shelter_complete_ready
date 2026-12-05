# transaction-safety

Source SHA: `9146bded7fe237d8c5611ec427d6b551a9736195`

Matched 144 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- Idempotent, additive SQLite migration. Run against backend/showcase.sqlite3.… — `backend/migrations/20261115_daily_schedule.py:L1`
- adoption_showcase.py — `backend/adoption_showcase.py:L1`
- Read-only adoption-speed adapter for a separately authorized showcase copy. No… — `backend/adoption_showcase.py:L1`
- ShowcaseAdoptionService — `backend/adoption_showcase.py:L65`
- care_dialogue_cases.py — `backend/care_dialogue_cases.py:L1`
- care_workflow_cases.py — `backend/care_workflow_cases.py:L1`
- cascade_compensation.py — `backend/cascade_compensation.py:L1`
- chat_drafts.py — `backend/chat_drafts.py:L1`
- Server-only clarification binding; task version is a tombstone CAS. — `backend/chat_drafts.py:L77`
- report_reversal.py — `backend/report_reversal.py:L1`
- weekly_schema.py — `backend/weekly_schema.py:L1`
- reconcile_showcase_roster.py — `scripts/reconcile_showcase_roster.py:L1`
- test_adoption_showcase.py — `tests/test_adoption_showcase.py:L1`
- ShowcaseTests — `tests/test_adoption_showcase.py:L16`
- load_showcase_predictor() — `backend/adoption_routes.py:L27`
- Optional AI tools; no dependency on the shelter's forecasting models. — `backend/ai_tools.py:L1`
- Deterministic source identity selection for the isolated 80-dog showcase. Read… — `backend/bifor_dataset.py:L1`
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

## Edges
- adoption_showcase.py → ShowcaseAdoptionService (contains; EXTRACTED)
- Read-only adoption-speed adapter for a separately authorized showcase copy. No… → adoption_showcase.py (rationale_for; EXTRACTED)
- chat_drafts.py → report_reversal.py (imports; EXTRACTED)
- SharedMigrationTests → .test_fresh_and_repeated_migration_preserve_data() (method; EXTRACTED)
- SharedMigrationTests → .test_legacy_agent_migration_is_atomic_and_retryable() (method; EXTRACTED)
- weekly_schema.py → chat_drafts.py (imports; EXTRACTED)
- weekly_schema.py → report_reversal.py (imports; EXTRACTED)
- run_case() → setup_case() (calls; EXTRACTED)
- test_adoption_showcase.py → adoption_showcase.py (imports_from; EXTRACTED)
- test_adoption_showcase.py → reconcile_showcase_roster.py (imports_from; EXTRACTED)
- test_adoption_showcase.py → ShowcaseTests (contains; EXTRACTED)
- ShowcaseTests → ShowcaseAdoptionService (uses; INFERRED)
- adoption_routes.py → load_showcase_predictor() (contains; EXTRACTED)
- adoption_routes.py → ShowcaseAdoptionService (imports; EXTRACTED)
- load_showcase_predictor() → AdoptionSpeedPredictor (calls; EXTRACTED)
- service() → load_showcase_predictor() (calls; EXTRACTED)
- service() → ShowcaseAdoptionService (calls; EXTRACTED)
- adoption_showcase.py → adoption_priority_policy.py (imports_from; EXTRACTED)
- adoption_showcase.py → rank_candidates() (imports; EXTRACTED)
- adoption_showcase.py → validate_answers() (imports; EXTRACTED)
- adoption_showcase.py → fingerprint() (contains; EXTRACTED)
- adoption_showcase.py → load_reviews() (contains; EXTRACTED)
- adoption_showcase.py → profile() (contains; EXTRACTED)
- adoption_showcase.py → verified_review() (contains; EXTRACTED)
- adoption_showcase.py → adoption_speed.py (imports_from; EXTRACTED)
- adoption_showcase.py → AdoptionSpeedPredictor (imports; EXTRACTED)
- adoption_showcase.py → validate_profile() (imports; EXTRACTED)
- adoption_showcase.py → hashlib (imports; EXTRACTED)
- adoption_showcase.py → json (imports; EXTRACTED)
- adoption_showcase.py → pathlib (imports_from; EXTRACTED)
- ShowcaseAdoptionService → .__init__() (method; EXTRACTED)
- ShowcaseAdoptionService → .public_questionnaire() (method; EXTRACTED)
- ShowcaseAdoptionService → .recommendations() (method; EXTRACTED)
- agent_evaluation.py → weekly_schema.py (imports_from; EXTRACTED)
- Optional AI tools; no dependency on the shelter's forecasting models. → ai_tools.py (rationale_for; EXTRACTED)
- Deterministic source identity selection for the isolated 80-dog showcase. Read… → bifor_dataset.py (rationale_for; EXTRACTED)
- Held-out authored conversations; not imported by runtime intent recognition.… → care_dialogue_cases.py (rationale_for; EXTRACTED)
- care_recovery.py → cascade_compensation.py (imports; EXTRACTED)
- cascade_compensation.py → _availability() (contains; EXTRACTED)
- cascade_compensation.py → _current() (contains; EXTRACTED)
