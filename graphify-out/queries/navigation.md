# navigation

Source SHA: `8deca980ae68cc2239377e5e61c231e34a2bdb6d`

Matched 77 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- HTTP routes mounted inside the existing authenticated schedule router. The… — `backend/recovery_routes.py:L1`
- react-router-dom@^6.28.0 — `frontend/package.json:L15`
- react-router-dom — `frontend/package.json:L15`
- Bounded semantic-router pilot, NOT full-agent or independent-test-set… — `tests/run_chatbot_semantic_pilot.py:L1`
- .test_shared_router_covers_all_operation_types() — `tests/test_chat_report_drafts.py:L1535`
- recovery_routes.py — `backend/recovery_routes.py:L1`
- mount_recovery_routes() — `backend/recovery_routes.py:L11`
- login() — `frontend/src/App.tsx:L72`
- test_recovery_routes.py — `tests/test_recovery_routes.py:L1`
- RouteTests — `tests/test_recovery_routes.py:L19`
- login() — `backend/main.py:L59`
- LoginInput — `backend/main.py:L41`
- Bind a preview to the authenticated login without retaining bearer credentials. — `backend/report_reversal.py:L395`
- Return bounded-source navigation candidates, never graph or runtime edges. Only… — `scripts/build_graphify_index.py:L142`
- Per-module navigation, with bounded symbols and adjacent dependencies. — `scripts/build_graphify_index.py:L179`
- Explain proposed operational review routes; never authorize or alter legacy. — `scripts/document_governance.py:L353`
- Execute frozen workflow scenarios through real authenticated HTTP routes. Each… — `tests/run_hybrid_scenarios.py:L1`
- .login() — `tests/test_agent_live_api.py:L25`
- .test_removed_routes() — `tests/test_agent_live_api.py:L144`
- .test_amendment_chat_confirmation_same_user_new_login_is_rejected() — `tests/test_chat_report_drafts.py:L1484`
- .test_draft_cannot_confirm_after_new_login() — `tests/test_chat_report_drafts.py:L1491`
- .test_read_route_and_agent_share_entity_ambiguity() — `tests/test_chat_report_drafts.py:L1772`
- .test_retired_demo_reset_routes_never_modify_data() — `tests/test_chat_workflows.py:L138`
- .test_staff_no_manager_navigation() — `tests/test_chat_workflows.py:L72`
- route_font() — `tests/test_chatbot_visual_regression.py:L20`
- .test_health_and_login_do_not_import_prediction_or_solver_libraries() — `tests/test_cold_start.py:L42`
- .routes() — `tests/test_document_governance.py:L1253`
- Reuse existing synthetic graph fixtures; only exercise new decision routes. — `tests/test_document_governance.py:L1249`
- .test_module_navigation_local_import_locations_are_not_graph_edges() — `tests/test_graphify_retrieval.py:L103`
- .test_query_bounded_and_module_navigation() — `tests/test_graphify_retrieval.py:L155`
- RecoveryPropertiesUnavailable — `tests/test_recovery_properties.py:L10`
- .login() — `tests/test_weekly_schedule.py:L66`
- .test_chat_schedule_preview_rejects_new_login_and_exact_expiry() — `tests/test_weekly_schedule.py:L3759`
- .test_chat_schedule_session_clear_is_login_scoped_and_session_expiry_rechecked() — `tests/test_weekly_schedule.py:L3854`
- .test_photo_commit_constraint_failure_rolls_back_and_compensates_both_routes() — `tests/test_weekly_schedule.py:L1806`

## Edges
- login() → LoginInput (references; EXTRACTED)
- recovery_routes.py → mount_recovery_routes() (contains; EXTRACTED)
- HTTP routes mounted inside the existing authenticated schedule router. The… → recovery_routes.py (rationale_for; EXTRACTED)
- react-router-dom@^6.28.0 → react-router-dom (declares; EXTRACTED)
- test_recovery_routes.py → recovery_routes.py (imports_from; EXTRACTED)
- test_recovery_routes.py → RouteTests (contains; EXTRACTED)
- .test_chat_schedule_preview_rejects_new_login_and_exact_expiry() → .login() (calls; EXTRACTED)
- .test_chat_schedule_session_clear_is_login_scoped_and_session_expiry_rechecked() → .login() (calls; EXTRACTED)
- main.py → login() (contains; EXTRACTED)
- main.py → LoginInput (contains; EXTRACTED)
- login() → refresh_consistency_safely() (calls; EXTRACTED)
- login() → token_for() (calls; EXTRACTED)
- login() → post (references; EXTRACTED)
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

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/services/api.ts — L80, L148 (2 matches)
- frontend/src/App.tsx — L8, L13, L15, L16 (5 matches)
- frontend/src/components/animals/AnimalForm.tsx — L30, L67, L81 (3 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L18, L32 (2 matches)
- frontend/src/components/common/DailyTimeline.tsx — L66, L72 (2 matches)
- frontend/src/components/common/NotificationCenter.tsx — L25 (1 matches)
- frontend/src/components/common/ResourceOverview.tsx — L26, L27 (2 matches)
- frontend/src/components/common/ShelterChat.tsx — L66, L68, L229, L235 (4 matches)
- frontend/src/components/common/SmartPanels.tsx — L36, L82, L96, L131 (6 matches)
- frontend/src/main.tsx — L4, L14, L16 (3 matches)
- frontend/src/pages/AnimalCreate.tsx — L2 (1 matches)
- frontend/src/pages/AnimalDetail.tsx — L27, L30, L37 (3 matches)
- frontend/src/pages/AnimalList.tsx — L17 (1 matches)
- frontend/src/pages/Dashboard.tsx — L13, L19 (2 matches)
- frontend/src/pages/HealthPage.tsx — L34 (1 matches)
- frontend/src/pages/StaffHome.tsx — L46, L47, L118, L126 (5 matches)
