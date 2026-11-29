# navigation

Source SHA: `0f67b46cbbf5471de07ae12a1f208460ab2c2b35`

Matched 30 nodes; showing 30 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- react-router-dom@^6.28.0 — `frontend/package.json:L15`
- react-router-dom — `frontend/package.json:L15`
- Bounded semantic-router pilot, NOT full-agent or independent-test-set… — `tests/run_chatbot_semantic_pilot.py:L1`
- .test_shared_router_covers_all_operation_types() — `tests/test_chat_report_drafts.py:L585`
- login() — `frontend/src/App.tsx:L71`
- login() — `backend/main.py:L60`
- LoginInput — `backend/main.py:L42`
- Bind a preview to the authenticated login without retaining bearer credentials. — `backend/report_reversal.py:L334`
- Per-module navigation, with bounded symbols and adjacent dependencies. — `scripts/build_graphify_index.py:L141`
- Execute frozen workflow scenarios through real authenticated HTTP routes. Each… — `tests/run_hybrid_scenarios.py:L1`
- .login() — `tests/test_agent_live_api.py:L25`
- .test_removed_routes() — `tests/test_agent_live_api.py:L144`
- .test_chat_reversal_preview_reused_by_formal_route() — `tests/test_chat_report_drafts.py:L483`
- .test_draft_cannot_confirm_after_new_login() — `tests/test_chat_report_drafts.py:L541`
- .test_read_route_and_agent_share_entity_ambiguity() — `tests/test_chat_report_drafts.py:L798`
- .test_reversal_preview_same_user_new_login_is_rejected() — `tests/test_chat_report_drafts.py:L530`
- .test_staff_no_manager_navigation() — `tests/test_chat_workflows.py:L69`
- login() — `tests/test_chatbot_browser_acceptance.py:L57`
- .test_e2e_01_manager_login_and_authorization() — `tests/test_chatbot_browser_acceptance.py:L153`
- .test_e2e_02_caregiver_login_and_authorization() — `tests/test_chatbot_browser_acceptance.py:L158`
- .test_n3_navigation_landmarks_and_role() — `tests/test_chatbot_browser_acceptance.py:L280`
- route_font() — `tests/test_chatbot_visual_regression.py:L20`
- .test_health_and_login_do_not_import_prediction_or_solver_libraries() — `tests/test_cold_start.py:L13`
- .test_query_bounded_and_module_navigation() — `tests/test_graphify_retrieval.py:L67`
- .login() — `tests/test_weekly_schedule.py:L60`
- App.tsx — `frontend/src/App.tsx:L1`
- App() — `frontend/src/App.tsx:L17`
- links — `frontend/src/App.tsx:L9`
- pageLabel() — `frontend/src/App.tsx:L11`
- staffLinks — `frontend/src/App.tsx:L10`

## Edges
- login() → LoginInput (references; EXTRACTED)
- react-router-dom@^6.28.0 → react-router-dom (declares; EXTRACTED)
- App.tsx → App() (contains; EXTRACTED)
- App.tsx → links (contains; EXTRACTED)
- App.tsx → pageLabel() (contains; EXTRACTED)
- App.tsx → staffLinks (contains; EXTRACTED)
- App.tsx → react-router-dom (imports_from; EXTRACTED)
- App() → login() (contains; EXTRACTED)
- App() → pageLabel() (calls; EXTRACTED)
- main.py → login() (contains; EXTRACTED)
- main.py → LoginInput (contains; EXTRACTED)
- login() → refresh_consistency_safely() (calls; EXTRACTED)
- login() → token_for() (calls; EXTRACTED)
- login() → post (references; EXTRACTED)
- LoginInput → BaseModel (inherits; EXTRACTED)
- Bind a preview to the authenticated login without retaining bearer credentials. → authorization_context() (rationale_for; EXTRACTED)
- package.json → react-router-dom (imports; EXTRACTED)
- dependencies → react-router-dom@^6.28.0 (contains; EXTRACTED)
- App.tsx → ShelterChat.tsx (imports_from; EXTRACTED)
- App.tsx → ShelterChat() (imports; EXTRACTED)
- App.tsx → SmartPanels.tsx (imports_from; EXTRACTED)
- App.tsx → ConsistencySync() (imports; EXTRACTED)
- App.tsx → frontend_src_mobile (imports_from; EXTRACTED)
- App.tsx → AgentEvaluation.tsx (imports_from; EXTRACTED)
- App.tsx → AgentEvaluation() (imports; EXTRACTED)
- App.tsx → AnimalCreate.tsx (imports_from; EXTRACTED)
- App.tsx → AnimalCreate() (imports; EXTRACTED)
- App.tsx → AnimalDetail.tsx (imports_from; EXTRACTED)
- App.tsx → AnimalDetail() (imports; EXTRACTED)
- App.tsx → AnimalList.tsx (imports_from; EXTRACTED)
- App.tsx → AnimalList() (imports; EXTRACTED)
- App.tsx → Dashboard.tsx (imports_from; EXTRACTED)
- App.tsx → Dashboard() (imports; EXTRACTED)
- App.tsx → EvaluationPage.tsx (imports_from; EXTRACTED)
- App.tsx → EvaluationPage() (imports; EXTRACTED)
- App.tsx → HealthPage.tsx (imports_from; EXTRACTED)
- App.tsx → ResourcePage.tsx (imports_from; EXTRACTED)
- App.tsx → ResourcePage() (imports; EXTRACTED)
- App.tsx → StaffHome.tsx (imports_from; EXTRACTED)
- App.tsx → StaffHome() (imports; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/services/api.ts — L67, L101 (2 matches)
- frontend/src/App.tsx — L7, L12, L14, L15 (5 matches)
- frontend/src/components/animals/AnimalForm.tsx — L30, L67, L81 (3 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L18, L32 (2 matches)
- frontend/src/components/common/DailyTimeline.tsx — L66, L72 (2 matches)
- frontend/src/components/common/ResourceOverview.tsx — L26, L27 (2 matches)
- frontend/src/components/common/ShelterChat.tsx — L154 (1 matches)
- frontend/src/components/common/SmartPanels.tsx — L36, L79, L114, L117 (5 matches)
- frontend/src/main.tsx — L4, L14, L16 (3 matches)
- frontend/src/pages/AnimalCreate.tsx — L2 (1 matches)
- frontend/src/pages/AnimalDetail.tsx — L27, L30, L37 (3 matches)
- frontend/src/pages/AnimalList.tsx — L17 (1 matches)
- frontend/src/pages/Dashboard.tsx — L15 (1 matches)
- frontend/src/pages/HealthPage.tsx — L32 (1 matches)
- frontend/src/pages/StaffHome.tsx — L42, L43, L122, L131 (5 matches)
