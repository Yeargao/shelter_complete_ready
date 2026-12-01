# navigation

Source SHA: `b98ab1fcd162eb71b2f8cd64b4cdf491e8108f43`

Matched 73 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- HTTP routes mounted inside the existing authenticated schedule router. The… — `backend/recovery_routes.py:L1`
- react-router-dom@^6.28.0 — `frontend/package.json:L15`
- react-router-dom — `frontend/package.json:L15`
- Bounded semantic-router pilot, NOT full-agent or independent-test-set… — `tests/run_chatbot_semantic_pilot.py:L1`
- .test_shared_router_covers_all_operation_types() — `tests/test_chat_report_drafts.py:L750`
- recovery_routes.py — `backend/recovery_routes.py:L1`
- mount_recovery_routes() — `backend/recovery_routes.py:L11`
- login() — `frontend/src/App.tsx:L72`
- test_recovery_routes.py — `tests/test_recovery_routes.py:L1`
- RouteTests — `tests/test_recovery_routes.py:L19`
- login() — `backend/main.py:L59`
- LoginInput — `backend/main.py:L41`
- Bind a preview to the authenticated login without retaining bearer credentials. — `backend/report_reversal.py:L315`
- Per-module navigation, with bounded symbols and adjacent dependencies. — `scripts/build_graphify_index.py:L141`
- Execute frozen workflow scenarios through real authenticated HTTP routes. Each… — `tests/run_hybrid_scenarios.py:L1`
- .login() — `tests/test_agent_live_api.py:L25`
- .test_removed_routes() — `tests/test_agent_live_api.py:L144`
- .test_amendment_chat_confirmation_same_user_new_login_is_rejected() — `tests/test_chat_report_drafts.py:L699`
- .test_draft_cannot_confirm_after_new_login() — `tests/test_chat_report_drafts.py:L706`
- .test_read_route_and_agent_share_entity_ambiguity() — `tests/test_chat_report_drafts.py:L980`
- .test_retired_demo_reset_routes_never_modify_data() — `tests/test_chat_workflows.py:L138`
- .test_staff_no_manager_navigation() — `tests/test_chat_workflows.py:L72`
- login() — `tests/test_chatbot_browser_acceptance.py:L59`
- .test_e2e_01_manager_login_and_authorization() — `tests/test_chatbot_browser_acceptance.py:L155`
- .test_e2e_02_caregiver_login_and_authorization() — `tests/test_chatbot_browser_acceptance.py:L160`
- .test_n3_navigation_landmarks_and_role() — `tests/test_chatbot_browser_acceptance.py:L282`
- route_font() — `tests/test_chatbot_visual_regression.py:L20`
- .test_health_and_login_do_not_import_prediction_or_solver_libraries() — `tests/test_cold_start.py:L42`
- .test_query_bounded_and_module_navigation() — `tests/test_graphify_retrieval.py:L90`
- RecoveryPropertiesUnavailable — `tests/test_recovery_properties.py:L10`
- .login() — `tests/test_weekly_schedule.py:L66`
- amendment_notifications() — `backend/recovery_routes.py:L44`
- amendment_options() — `backend/recovery_routes.py:L28`
- amendment_photo() — `backend/recovery_routes.py:L68`
- apply_amendment() — `backend/recovery_routes.py:L106`

## Edges
- login() → LoginInput (references; EXTRACTED)
- recovery_routes.py → mount_recovery_routes() (contains; EXTRACTED)
- mount_recovery_routes() → amendment_notifications() (contains; EXTRACTED)
- mount_recovery_routes() → amendment_options() (contains; EXTRACTED)
- mount_recovery_routes() → amendment_photo() (contains; EXTRACTED)
- mount_recovery_routes() → apply_amendment() (contains; EXTRACTED)
- HTTP routes mounted inside the existing authenticated schedule router. The… → recovery_routes.py (rationale_for; EXTRACTED)
- react-router-dom@^6.28.0 → react-router-dom (declares; EXTRACTED)
- test_recovery_routes.py → recovery_routes.py (imports_from; EXTRACTED)
- test_recovery_routes.py → RouteTests (contains; EXTRACTED)
- main.py → login() (contains; EXTRACTED)
- main.py → LoginInput (contains; EXTRACTED)
- login() → refresh_consistency_safely() (calls; EXTRACTED)
- login() → token_for() (calls; EXTRACTED)
- login() → post (references; EXTRACTED)
- LoginInput → BaseModel (inherits; EXTRACTED)
- recovery_routes.py → read() (imports; EXTRACTED)
- recovery_routes.py → report_notes.py (imports_from; EXTRACTED)
- recovery_routes.py → fastapi (imports_from; EXTRACTED)
- recovery_routes.py → fastapi_responses (imports_from; EXTRACTED)
- recovery_routes.py → pydantic (imports_from; EXTRACTED)
- mount_recovery_routes() → read() (calls; EXTRACTED)
- mount_recovery_routes() → clinical_date_amend() (contains; EXTRACTED)
- mount_recovery_routes() → clinical_date_preview() (contains; EXTRACTED)
- mount_recovery_routes() → clinical_records() (contains; EXTRACTED)
- mount_recovery_routes() → clinical_void_apply() (contains; EXTRACTED)
- mount_recovery_routes() → clinical_void_preview() (contains; EXTRACTED)
- mount_recovery_routes() → decide_correction() (contains; EXTRACTED)
- mount_recovery_routes() → list_amendments() (contains; EXTRACTED)
- mount_recovery_routes() → list_care_facts() (contains; EXTRACTED)
- mount_recovery_routes() → list_corrections() (contains; EXTRACTED)
- mount_recovery_routes() → preview_amendment() (contains; EXTRACTED)
- mount_recovery_routes() → preview_care_fact() (contains; EXTRACTED)
- mount_recovery_routes() → read_amendment_notification() (contains; EXTRACTED)
- mount_recovery_routes() → reject_amendment() (contains; EXTRACTED)
- mount_recovery_routes() → reversal_notification_read() (contains; EXTRACTED)
- mount_recovery_routes() → reversal_notifications() (contains; EXTRACTED)
- mount_recovery_routes() → review_care_fact() (contains; EXTRACTED)
- mount_recovery_routes() → submit_amendment() (contains; EXTRACTED)
- mount_recovery_routes() → submit_correction() (contains; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/services/api.ts — L67, L131 (2 matches)
- frontend/src/App.tsx — L8, L13, L15, L16 (5 matches)
- frontend/src/components/animals/AnimalForm.tsx — L30, L67, L81 (3 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L18, L32 (2 matches)
- frontend/src/components/common/DailyTimeline.tsx — L66, L72 (2 matches)
- frontend/src/components/common/NotificationCenter.tsx — L25 (1 matches)
- frontend/src/components/common/ResourceOverview.tsx — L26, L27 (2 matches)
- frontend/src/components/common/ShelterChat.tsx — L155 (1 matches)
- frontend/src/components/common/SmartPanels.tsx — L36, L79, L114, L117 (5 matches)
- frontend/src/main.tsx — L4, L14, L16 (3 matches)
- frontend/src/pages/AnimalCreate.tsx — L2 (1 matches)
- frontend/src/pages/AnimalDetail.tsx — L27, L30, L37 (3 matches)
- frontend/src/pages/AnimalList.tsx — L17 (1 matches)
- frontend/src/pages/Dashboard.tsx — L13, L19 (2 matches)
- frontend/src/pages/HealthPage.tsx — L34 (1 matches)
- frontend/src/pages/StaffHome.tsx — L44, L45, L114, L122 (5 matches)
