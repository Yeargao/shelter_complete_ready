# navigation

Source SHA: `c9a38552d869de5dfef9300ea039109a755d6516`

Matched 89 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- HTTP routes mounted inside the existing authenticated schedule router. The… — `backend/recovery_routes.py:L1`
- react-router-dom@^6.28.0 — `frontend/package.json:L15`
- react-router-dom — `frontend/package.json:L15`
- Bounded semantic-router pilot, NOT full-agent or independent-test-set… — `tests/run_chatbot_semantic_pilot.py:L1`
- .test_shared_router_covers_all_operation_types() — `tests/test_chat_report_drafts.py:L1535`
- adoption_routes.py — `backend/adoption_routes.py:L1`
- unavailable() — `backend/adoption_routes.py:L17`
- recovery_routes.py — `backend/recovery_routes.py:L1`
- mount_recovery_routes() — `backend/recovery_routes.py:L11`
- login() — `frontend/src/App.tsx:L73`
- test_recovery_routes.py — `tests/test_recovery_routes.py:L1`
- RouteTests — `tests/test_recovery_routes.py:L19`
- login() — `backend/main.py:L59`
- LoginInput — `backend/main.py:L41`
- Bind a preview to the authenticated login without retaining bearer credentials. — `backend/report_reversal.py:L395`
- Return bounded-source navigation candidates, never graph or runtime edges. Only… — `scripts/build_graphify_index.py:L142`
- Per-module navigation, with bounded symbols and adjacent dependencies. — `scripts/build_graphify_index.py:L182`
- Explain proposed operational review routes; never authorize or alter legacy. — `scripts/document_governance.py:L353`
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
- .test_e2e_01_manager_login_and_authorization() — `tests/test_chatbot_browser_acceptance.py:L355`
- .test_e2e_02_caregiver_login_and_authorization() — `tests/test_chatbot_browser_acceptance.py:L360`
- .test_n3_navigation_landmarks_and_role() — `tests/test_chatbot_browser_acceptance.py:L520`
- route_font() — `tests/test_chatbot_visual_regression.py:L20`
- .test_health_and_login_do_not_import_prediction_or_solver_libraries() — `tests/test_cold_start.py:L42`
- .routes() — `tests/test_document_governance.py:L1253`
- Reuse existing synthetic graph fixtures; only exercise new decision routes. — `tests/test_document_governance.py:L1249`

## Edges
- adoption_routes.py → unavailable() (contains; EXTRACTED)
- login() → LoginInput (references; EXTRACTED)
- recovery_routes.py → mount_recovery_routes() (contains; EXTRACTED)
- HTTP routes mounted inside the existing authenticated schedule router. The… → recovery_routes.py (rationale_for; EXTRACTED)
- react-router-dom@^6.28.0 → react-router-dom (declares; EXTRACTED)
- test_recovery_routes.py → recovery_routes.py (imports_from; EXTRACTED)
- test_recovery_routes.py → RouteTests (contains; EXTRACTED)
- adoption_routes.py → questionnaire() (contains; EXTRACTED)
- adoption_routes.py → RecommendationInput (contains; EXTRACTED)
- adoption_routes.py → recommendations() (contains; EXTRACTED)
- adoption_routes.py → require_manager() (contains; EXTRACTED)
- adoption_routes.py → fastapi (imports_from; EXTRACTED)
- adoption_routes.py → pydantic (imports_from; EXTRACTED)
- adoption_routes.py → typing (imports_from; EXTRACTED)
- questionnaire() → unavailable() (calls; EXTRACTED)
- Isolated research-readiness boundary; no database or model side effects. → adoption_routes.py (rationale_for; EXTRACTED)
- recommendations() → unavailable() (calls; EXTRACTED)
- main.py → adoption_routes.py (imports_from; EXTRACTED)
- main.py → login() (contains; EXTRACTED)
- main.py → LoginInput (contains; EXTRACTED)
- login() → post (references; EXTRACTED)
- login() → refresh_consistency_safely() (calls; EXTRACTED)
- login() → token_for() (calls; EXTRACTED)
- LoginInput → BaseModel (inherits; EXTRACTED)
- recovery_routes.py → new_local_photo_writes() (imports; EXTRACTED)
- recovery_routes.py → read() (imports; EXTRACTED)
- recovery_routes.py → report_notes.py (imports_from; EXTRACTED)
- recovery_routes.py → fastapi (imports_from; EXTRACTED)
- recovery_routes.py → fastapi_responses (imports_from; EXTRACTED)
- recovery_routes.py → pydantic (imports_from; EXTRACTED)
- mount_recovery_routes() → new_local_photo_writes() (calls; EXTRACTED)
- mount_recovery_routes() → read() (calls; EXTRACTED)
- mount_recovery_routes() → amendment_notifications() (contains; EXTRACTED)
- mount_recovery_routes() → amendment_options() (contains; EXTRACTED)
- mount_recovery_routes() → amendment_photo() (contains; EXTRACTED)
- mount_recovery_routes() → apply_amendment() (contains; EXTRACTED)
- mount_recovery_routes() → clinical_date_amend() (contains; EXTRACTED)
- mount_recovery_routes() → clinical_date_preview() (contains; EXTRACTED)
- mount_recovery_routes() → clinical_records() (contains; EXTRACTED)
- mount_recovery_routes() → clinical_void_apply() (contains; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/services/api.ts — L81, L154 (2 matches)
- frontend/src/App.tsx — L9, L14, L16, L17 (5 matches)
- frontend/src/components/animals/AnimalForm.tsx — L30, L67, L81 (3 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L18, L32 (2 matches)
- frontend/src/components/common/DailyTimeline.tsx — L66, L72 (2 matches)
- frontend/src/components/common/NotificationCenter.tsx — L25 (1 matches)
- frontend/src/components/common/ResourceOverview.tsx — L26, L27 (2 matches)
- frontend/src/components/common/ShelterChat.tsx — L69, L72, L234 (3 matches)
- frontend/src/components/common/SmartPanels.tsx — L36, L79, L114, L117 (5 matches)
- frontend/src/main.tsx — L4, L14, L16 (3 matches)
- frontend/src/pages/AnimalCreate.tsx — L2 (1 matches)
- frontend/src/pages/AnimalDetail.tsx — L27, L30, L37 (3 matches)
- frontend/src/pages/AnimalList.tsx — L17 (1 matches)
- frontend/src/pages/Dashboard.tsx — L13, L19 (2 matches)
- frontend/src/pages/HealthPage.tsx — L34 (1 matches)
- frontend/src/pages/ResourcePage.tsx — L307, L362 (2 matches)
- frontend/src/pages/StaffHome.tsx — L46, L47, L118, L126 (5 matches)
