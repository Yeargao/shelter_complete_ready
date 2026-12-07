# navigation

Source SHA: `8630c8cd930257cc8f85e373cf4006151492bfc0`

Matched 114 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- HTTP routes mounted inside the existing authenticated schedule router. The… — `backend/recovery_routes.py:L1`
- react-router-dom@^6.28.0 — `frontend/package.json:L16`
- react-router-dom — `frontend/package.json:L16`
- Bounded semantic-router pilot, NOT full-agent or independent-test-set… — `tests/run_chatbot_semantic_pilot.py:L1`
- .test_shared_router_covers_all_operation_types() — `tests/test_chat_report_drafts.py:L1535`
- adoption_routes.py — `backend/adoption_routes.py:L1`
- unavailable() — `backend/adoption_routes.py:L18`
- recovery_routes.py — `backend/recovery_routes.py:L1`
- mount_recovery_routes() — `backend/recovery_routes.py:L11`
- login() — `frontend/src/App.tsx:L115`
- test_recovery_routes.py — `tests/test_recovery_routes.py:L1`
- RouteTests — `tests/test_recovery_routes.py:L19`
- unavailable() — `backend/clip_intake.py:L295`
- MemoryUnavailable — `backend/low_memory_runtime.py:L33`
- login() — `backend/main.py:L72`
- LoginInput — `backend/main.py:L54`
- Bind a preview to the authenticated login without retaining bearer credentials. — `backend/report_reversal.py:L395`
- Return bounded-source navigation candidates, never graph or runtime edges. Only… — `scripts/build_graphify_index.py:L142`
- Per-module navigation, with bounded symbols and adjacent dependencies. — `scripts/build_graphify_index.py:L182`
- Explain proposed operational review routes; never authorize or alter legacy. — `scripts/document_governance.py:L353`
- .login() — `tests/adoption_speed_browser.py:L24`
- .login() — `tests/bifor_browser.py:L25`
- login() — `tests/clip_dual_model_e2e.py:L44`
- Execute frozen workflow scenarios through real authenticated HTTP routes. Each… — `tests/run_hybrid_scenarios.py:L1`
- .test_routes_fail_closed() — `tests/test_adoption_readiness.py:L35`
- .login() — `tests/test_agent_live_api.py:L25`
- .test_removed_routes() — `tests/test_agent_live_api.py:L144`
- .test_amendment_chat_confirmation_same_user_new_login_is_rejected() — `tests/test_chat_report_drafts.py:L1484`
- .test_draft_cannot_confirm_after_new_login() — `tests/test_chat_report_drafts.py:L1491`
- .test_read_route_and_agent_share_entity_ambiguity() — `tests/test_chat_report_drafts.py:L1772`
- .test_retired_demo_reset_routes_never_modify_data() — `tests/test_chat_workflows.py:L138`
- .test_staff_no_manager_navigation() — `tests/test_chat_workflows.py:L72`
- login() — `tests/test_chatbot_browser_acceptance.py:L59`
- .test_e2e_01_manager_login_and_authorization() — `tests/test_chatbot_browser_acceptance.py:L356`
- .test_e2e_02_caregiver_login_and_authorization() — `tests/test_chatbot_browser_acceptance.py:L361`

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
- adoption_routes.py → parse_required_criteria() (imports; EXTRACTED)
- adoption_routes.py → preview_required_criteria() (imports; EXTRACTED)
- adoption_routes.py → validate_required_rewrite() (imports; EXTRACTED)
- adoption_routes.py → browse() (contains; EXTRACTED)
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
- adoption_routes.py → visual_enabled() (contains; EXTRACTED)
- adoption_routes.py → CachedAdoptionPredictor (imports; EXTRACTED)
- adoption_routes.py → load_reviews() (imports; EXTRACTED)
- adoption_routes.py → ShowcaseAdoptionService (imports; EXTRACTED)
- adoption_routes.py → AdoptionSpeedModel (imports; EXTRACTED)
- adoption_routes.py → AdoptionSpeedPredictor (imports; EXTRACTED)
- adoption_routes.py → SyntheticShowcaseAdoptionService (imports; EXTRACTED)
- adoption_routes.py → validate_showcase() (imports; EXTRACTED)
- adoption_routes.py → IndexIncomplete (imports; EXTRACTED)
- adoption_routes.py → PhotoRef (imports; EXTRACTED)
- adoption_routes.py → rank() (imports; EXTRACTED)
- adoption_routes.py → source_photos() (imports; EXTRACTED)
- adoption_routes.py → decode_data_url() (imports; EXTRACTED)
- adoption_routes.py → preview_photo() (imports; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/services/api.ts — L82, L183 (2 matches)
- frontend/src/App.tsx — L12, L17, L19, L20 (8 matches)
- frontend/src/components/animals/AnimalForm.tsx — L31, L32, L99, L113 (4 matches)
- frontend/src/components/animals/BiforReview.tsx — L58, L75 (2 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L19, L33 (2 matches)
- frontend/src/components/common/DailyTimeline.tsx — L66, L72 (2 matches)
- frontend/src/components/common/NotificationCenter.tsx — L39 (1 matches)
- frontend/src/components/common/ResourceOverview.tsx — L26, L27 (2 matches)
- frontend/src/components/common/ShelterChat.tsx — L70, L73, L242 (3 matches)
- frontend/src/components/common/SmartPanels.tsx — L36, L79, L114, L117 (5 matches)
- frontend/src/main.tsx — L4, L15, L17 (3 matches)
- frontend/src/pages/AdoptionPage.tsx — L28, L92 (2 matches)
- frontend/src/pages/AgentEvaluation.tsx — L12, L13 (2 matches)
- frontend/src/pages/AnimalCreate.tsx — L3, L5 (2 matches)
- frontend/src/pages/AnimalDetail.tsx — L28, L33, L40 (3 matches)
- frontend/src/pages/AnimalList.tsx — L19 (1 matches)
- frontend/src/pages/Dashboard.tsx — L10, L26, L27, L29 (13 matches)
- frontend/src/pages/HealthPage.tsx — L34 (1 matches)
