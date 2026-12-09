# navigation

Source SHA: `708255be18e2472fea2a2ac585b4efb4a3c686ca`

Matched 125 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- HTTP routes mounted inside the existing authenticated schedule router. The… — `backend/recovery_routes.py:L1`
- react-router-dom@^6.28.0 — `frontend/package.json:L16`
- react-router-dom — `frontend/package.json:L16`
- Bounded semantic-router pilot, NOT full-agent or independent-test-set… — `tests/run_chatbot_semantic_pilot.py:L1`
- .test_shared_router_covers_all_operation_types() — `tests/test_chat_report_drafts.py:L1675`
- adoption_routes.py — `backend/adoption_routes.py:L1`
- unavailable() — `backend/adoption_routes.py:L18`
- recovery_routes.py — `backend/recovery_routes.py:L1`
- mount_recovery_routes() — `backend/recovery_routes.py:L11`
- login() — `frontend/src/App.tsx:L114`
- test_recovery_routes.py — `tests/test_recovery_routes.py:L1`
- RouteTests — `tests/test_recovery_routes.py:L19`
- unavailable() — `backend/clip_intake.py:L295`
- MemoryUnavailable — `backend/low_memory_runtime.py:L35`
- Only small JSON requests to the existing staff report route. — `backend/low_memory_runtime.py:L257`
- login() — `backend/main.py:L72`
- LoginInput — `backend/main.py:L54`
- Bind a preview to the authenticated login without retaining bearer credentials. — `backend/report_reversal.py:L395`
- Bounded per-process dedup for the already authorized manager login dispatch.… — `backend/resource_initial_dispatch.py:L1`
- Return bounded-source navigation candidates, never graph or runtime edges. Only… — `scripts/build_graphify_index.py:L142`
- Per-module navigation, with bounded symbols and adjacent dependencies. — `scripts/build_graphify_index.py:L182`
- Explain proposed operational review routes; never authorize or alter legacy. — `scripts/document_governance.py:L353`
- login() — `scripts/measure_resource_app.py:L35`
- .login() — `tests/adoption_speed_browser.py:L24`
- .login() — `tests/bifor_browser.py:L25`
- login() — `tests/clip_dual_model_e2e.py:L44`
- Execute frozen workflow scenarios through real authenticated HTTP routes. Each… — `tests/run_hybrid_scenarios.py:L1`
- .test_routes_fail_closed() — `tests/test_adoption_readiness.py:L35`
- .login() — `tests/test_agent_live_api.py:L25`
- .test_removed_routes() — `tests/test_agent_live_api.py:L144`
- .test_amendment_chat_confirmation_same_user_new_login_is_rejected() — `tests/test_chat_report_drafts.py:L1624`
- .test_chat_amendment_semantic_unavailable_keeps_local_question() — `tests/test_chat_report_drafts.py:L1535`
- .test_draft_cannot_confirm_after_new_login() — `tests/test_chat_report_drafts.py:L1631`
- .test_read_route_and_agent_share_entity_ambiguity() — `tests/test_chat_report_drafts.py:L1912`
- .test_retired_demo_reset_routes_never_modify_data() — `tests/test_chat_workflows.py:L138`

## Edges
- adoption_routes.py → unavailable() (contains; EXTRACTED)
- adoption_routes.py → MemoryUnavailable (imports; EXTRACTED)
- login() → LoginInput (references; EXTRACTED)
- recovery_routes.py → mount_recovery_routes() (contains; EXTRACTED)
- HTTP routes mounted inside the existing authenticated schedule router. The… → recovery_routes.py (rationale_for; EXTRACTED)
- react-router-dom@^6.28.0 → react-router-dom (declares; EXTRACTED)
- test_recovery_routes.py → recovery_routes.py (imports_from; EXTRACTED)
- test_recovery_routes.py → RouteTests (contains; EXTRACTED)
- adoption_routes.py → enabled() (imports; EXTRACTED)
- adoption_routes.py → is_path() (imports; EXTRACTED)
- adoption_routes.py → adoption_paging.py (imports_from; EXTRACTED)
- adoption_routes.py → BrowsePage (imports; EXTRACTED)
- adoption_routes.py → present_ranked() (imports; EXTRACTED)
- adoption_routes.py → parse_required_criteria() (imports; EXTRACTED)
- adoption_routes.py → preview_required_criteria() (imports; EXTRACTED)
- adoption_routes.py → validate_required_rewrite() (imports; EXTRACTED)
- adoption_routes.py → browse() (contains; EXTRACTED)
- adoption_routes.py → browse_page() (contains; EXTRACTED)
- adoption_routes.py → BrowseFilters (contains; EXTRACTED)
- adoption_routes.py → BrowseInput (contains; EXTRACTED)
- adoption_routes.py → criteria_preview() (contains; EXTRACTED)
- adoption_routes.py → _criteria_proposer() (contains; EXTRACTED)
- adoption_routes.py → CriteriaPreviewInput (contains; EXTRACTED)
- adoption_routes.py → load_service() (contains; EXTRACTED)
- adoption_routes.py → load_showcase_predictor() (contains; EXTRACTED)
- adoption_routes.py → load_speed_service() (contains; EXTRACTED)
- adoption_routes.py → questionnaire() (contains; EXTRACTED)
- adoption_routes.py → RecommendationInput (contains; EXTRACTED)
- adoption_routes.py → recommendations() (contains; EXTRACTED)
- adoption_routes.py → service() (contains; EXTRACTED)
- adoption_routes.py → snapshot_photo() (contains; EXTRACTED)
- adoption_routes.py → SnapshotPageInput (contains; EXTRACTED)
- adoption_routes.py → visual_enabled() (contains; EXTRACTED)
- adoption_routes.py → CachedAdoptionPredictor (imports; EXTRACTED)
- adoption_routes.py → load_reviews() (imports; EXTRACTED)
- adoption_routes.py → ShowcaseAdoptionService (imports; EXTRACTED)
- adoption_routes.py → adoption_snapshot.py (imports_from; EXTRACTED)
- adoption_routes.py → RevisionWatch (imports; EXTRACTED)
- adoption_routes.py → session_key() (imports; EXTRACTED)
- adoption_routes.py → SnapshotCapacity (imports; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/services/api.ts — L82, L188 (2 matches)
- frontend/src/App.tsx — L11, L16, L18, L19 (8 matches)
- frontend/src/components/animals/AnimalForm.tsx — L31, L32, L99, L113 (4 matches)
- frontend/src/components/animals/BiforReview.tsx — L58, L75 (2 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L19, L33 (2 matches)
- frontend/src/components/common/DailyTimeline.tsx — L66, L72 (2 matches)
- frontend/src/components/common/NotificationCenter.tsx — L39 (1 matches)
- frontend/src/components/common/ResourceOverview.tsx — L26, L27 (2 matches)
- frontend/src/components/common/ShelterChat.tsx — L71, L74, L243 (3 matches)
- frontend/src/components/common/SmartPanels.tsx — L36, L79, L114, L117 (5 matches)
- frontend/src/main.tsx — L4, L15, L17 (3 matches)
- frontend/src/pages/AdoptionPage.tsx — L29, L117 (2 matches)
- frontend/src/pages/AgentEvaluation.tsx — L13, L14 (2 matches)
- frontend/src/pages/AnimalCreate.tsx — L3, L5 (2 matches)
- frontend/src/pages/AnimalDetail.tsx — L28, L33, L40 (3 matches)
- frontend/src/pages/AnimalList.tsx — L20 (1 matches)
- frontend/src/pages/Dashboard.tsx — L9, L34, L36, L39 (15 matches)
- frontend/src/pages/HealthPage.tsx — L34 (1 matches)
