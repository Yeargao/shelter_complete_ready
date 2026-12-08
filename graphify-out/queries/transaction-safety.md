# transaction-safety

Source SHA: `3163dc748da4c48225226644959d9195ad441205`

Matched 192 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- Idempotent, additive SQLite migration. Run against backend/showcase.sqlite3.… — `backend/migrations/20261115_daily_schedule.py:L1`
- adoption_showcase.py — `backend/adoption_showcase.py:L1`
- Read-only adoption-speed adapter for a separately authorized showcase copy. No… — `backend/adoption_showcase.py:L1`
- ShowcaseAdoptionService — `backend/adoption_showcase.py:L65`
- bifor_showcase_index.py — `backend/bifor_showcase_index.py:L1`
- is_showcase_path() — `backend/bifor_showcase_index.py:L22`
- Versioned SQLite-backed BIFOR gallery for the independent synthetic showcase.… — `backend/bifor_showcase_index.py:L1`
- bifor_showcase_seed.py — `backend/bifor_showcase_seed.py:L1`
- create_showcase() — `backend/bifor_showcase_seed.py:L47`
- Offline creation of an independent, synthetic-care BIFOR showcase. No training,… — `backend/bifor_showcase_seed.py:L1`
- SyntheticShowcaseAdoptionService — `backend/bifor_showcase_seed.py:L116`
- validate_showcase() — `backend/bifor_showcase_seed.py:L111`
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
- test_bifor_showcase_index.py — `tests/test_bifor_showcase_index.py:L1`
- test_bifor_showcase_seed.py — `tests/test_bifor_showcase_seed.py:L1`
- ShowcaseSeedTests — `tests/test_bifor_showcase_seed.py:L13`
- XGBoost-only, disposable 80-dog academic showcase. No re-identification… — `backend/adoption_only_runtime.py:L1`
- load_showcase_predictor() — `backend/adoption_routes.py:L29`
- Disposable native AdoptionSpeed scores for the isolated Linux showcase. — `backend/adoption_score_cache.py:L1`
- refresh_showcase_scores() — `backend/adoption_score_cache.py:L110`
- Optional AI tools; no dependency on the shelter's forecasting models. — `backend/ai_tools.py:L1`
- Deterministic source identity selection for the isolated 80-dog showcase. Read… — `backend/bifor_dataset.py:L1`
- Opt-in CLIP intake review on the isolated showcase. No identity verdict,… — `backend/clip_intake.py:L1`
- One-time immutable migration evidence for legacy care and schedule rows.… — `backend/historical_recovery.py:L1`
- Opt-in, Linux cgroup-aware execution of the two showcase models. The web… — `backend/low_memory_runtime.py:L1`
- Stream the exact legacy json.dumps(list_of_dicts) bytes into the CAS digest. — `backend/resource_revision.py:L1`

## Edges
- refresh_showcase_scores() → SyntheticShowcaseAdoptionService (calls; EXTRACTED)
- adoption_showcase.py → ShowcaseAdoptionService (contains; EXTRACTED)
- Read-only adoption-speed adapter for a separately authorized showcase copy. No… → adoption_showcase.py (rationale_for; EXTRACTED)
- bifor_showcase_index.py → is_showcase_path() (contains; EXTRACTED)
- bifor_showcase_index.py → bifor_showcase_seed.py (imports_from; EXTRACTED)
- bifor_showcase_index.py → validate_showcase() (imports; EXTRACTED)
- Versioned SQLite-backed BIFOR gallery for the independent synthetic showcase.… → bifor_showcase_index.py (rationale_for; EXTRACTED)
- bifor_showcase_seed.py → adoption_showcase.py (imports_from; EXTRACTED)
- bifor_showcase_seed.py → ShowcaseAdoptionService (imports; EXTRACTED)
- bifor_showcase_seed.py → create_showcase() (contains; EXTRACTED)
- bifor_showcase_seed.py → SyntheticShowcaseAdoptionService (contains; EXTRACTED)
- bifor_showcase_seed.py → validate_showcase() (contains; EXTRACTED)
- Offline creation of an independent, synthetic-care BIFOR showcase. No training,… → bifor_showcase_seed.py (rationale_for; EXTRACTED)
- SyntheticShowcaseAdoptionService → ShowcaseAdoptionService (uses; INFERRED)
- chat_drafts.py → report_reversal.py (imports; EXTRACTED)
- weekly_schema.py → chat_drafts.py (imports; EXTRACTED)
- weekly_schema.py → report_reversal.py (imports; EXTRACTED)
- test_adoption_showcase.py → adoption_showcase.py (imports_from; EXTRACTED)
- test_adoption_showcase.py → reconcile_showcase_roster.py (imports_from; EXTRACTED)
- test_adoption_showcase.py → ShowcaseTests (contains; EXTRACTED)
- ShowcaseTests → ShowcaseAdoptionService (uses; INFERRED)
- test_bifor_showcase_index.py → bifor_showcase_index.py (imports_from; EXTRACTED)
- test_bifor_showcase_index.py → bifor_showcase_seed.py (imports_from; EXTRACTED)
- test_bifor_showcase_seed.py → bifor_showcase_seed.py (imports_from; EXTRACTED)
- test_bifor_showcase_seed.py → ShowcaseSeedTests (contains; EXTRACTED)
- ShowcaseSeedTests → SyntheticShowcaseAdoptionService (uses; INFERRED)
- adoption_only_runtime.py → validate_showcase() (imports; EXTRACTED)
- XGBoost-only, disposable 80-dog academic showcase. No re-identification… → adoption_only_runtime.py (rationale_for; EXTRACTED)
- validate_db() → validate_showcase() (calls; EXTRACTED)
- adoption_routes.py → load_showcase_predictor() (contains; EXTRACTED)
- adoption_routes.py → ShowcaseAdoptionService (imports; EXTRACTED)
- adoption_routes.py → SyntheticShowcaseAdoptionService (imports; EXTRACTED)
- adoption_routes.py → validate_showcase() (imports; EXTRACTED)
- load_showcase_predictor() → AdoptionSpeedPredictor (calls; EXTRACTED)
- service() → load_showcase_predictor() (calls; EXTRACTED)
- service() → ShowcaseAdoptionService (calls; EXTRACTED)
- service() → SyntheticShowcaseAdoptionService (calls; EXTRACTED)
- service() → validate_showcase() (calls; EXTRACTED)
- adoption_score_cache.py → refresh_showcase_scores() (contains; EXTRACTED)
- adoption_score_cache.py → SyntheticShowcaseAdoptionService (imports; EXTRACTED)
