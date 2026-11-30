# interaction-events

Source SHA: `c6209b2a55b25804d1365dce081abd27840b48b9`

Matched 36 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- .test_chat_amendment_confirmation_submits_request_only() — `tests/test_chat_report_drafts.py:L591`
- handled() — `backend/chat_agent.py:L321`
- One parser for the exact preview and confirmation; no hidden slots. — `backend/chat_amendment.py:L57`
- confirm() — `backend/chat_drafts.py:L186`
- Persist a validated server-generated command, never client-submitted data. — `backend/chat_drafts.py:L133`
- submit_amendment() — `backend/recovery_routes.py:L59`
- submit_correction() — `backend/recovery_routes.py:L140`
- submit() — `backend/report_amendment.py:L161`
- confirm() — `frontend/src/components/common/ShelterChat.tsx:L105`
- HTTPRedirectHandler — `:`
- .confirm_draft() — `tests/run_hybrid_scenarios.py:L129`
- .confirm() — `tests/test_agent_live_api.py:L64`
- .submit() — `tests/test_care_recovery.py:L39`
- .test_confirmation_with_medical_record_protected() — `tests/test_care_recovery.py:L135`
- .submit() — `tests/test_care_workflow_dialogue.py:L29`
- .test_amendment_chat_confirmation_same_user_new_login_is_rejected() — `tests/test_chat_report_drafts.py:L699`
- .test_chat_amendment_clinical_date_and_evidence_are_confirmation_bound() — `tests/test_chat_report_drafts.py:L636`
- .test_chat_amendment_confirmation_invalid_after_dialogue_change() — `tests/test_chat_report_drafts.py:L665`
- .test_concurrent_cancel_and_confirm_linearizable() — `tests/test_chat_report_drafts.py:L409`
- .test_concurrent_confirmation_single_effect() — `tests/test_chat_report_drafts.py:L397`
- .test_draft_cancel_and_unconfirmed_write() — `tests/test_chat_report_drafts.py:L352`
- .test_draft_cannot_confirm_after_new_login() — `tests/test_chat_report_drafts.py:L706`
- .test_draft_cannot_confirm_after_session_expiration() — `tests/test_chat_report_drafts.py:L712`
- .test_read_interruption_retains_confirming_draft() — `tests/test_chat_report_drafts.py:L933`
- .submit_amendment_ui() — `tests/test_chatbot_browser_acceptance.py:L423`
- .test_e2e_06_confirm_exactly_one_report() — `tests/test_chatbot_browser_acceptance.py:L193`
- .test_e2e_17_mobile_chat_layout_and_confirmation() — `tests/test_chatbot_browser_acceptance.py:L626`
- .test_n3_chat_error_preserves_input_and_clear_requires_confirmation() — `tests/test_chatbot_browser_acceptance.py:L243`
- .test_two_roles_cancel_and_confirm_report() — `tests/test_chatbot_browser_acceptance.py:L641`
- .submit() — `tests/test_recovery_routes.py:L62`
- .test_http_submit_and_owner_filter() — `tests/test_recovery_routes.py:L66`
- .test_confirmed_performed_keeps_fact_protected() — `tests/test_recovery_v3.py:L143`
- .submit() — `tests/test_recovery_v5.py:L136`
- .test_submit_rolls_back() — `tests/test_report_history.py:L91`
- submit() — `tests/test_report_history.py:L29`

## Edges
- .test_confirmation_with_medical_record_protected() → .submit() (calls; EXTRACTED)
- .test_http_submit_and_owner_filter() → .submit() (calls; EXTRACTED)
- .test_submit_rolls_back() → submit() (calls; EXTRACTED)
- chat() → handled() (contains; EXTRACTED)
- handled() → record_function() (calls; EXTRACTED)
- report_draft() → confirm() (calls; EXTRACTED)
- One parser for the exact preview and confirmation; no hidden slots. → parse_canonical() (rationale_for; EXTRACTED)
- chat_drafts.py → confirm() (contains; EXTRACTED)
- confirm() → display_label() (calls; EXTRACTED)
- confirm() → live_status() (calls; EXTRACTED)
- confirm() → task() (calls; EXTRACTED)
- confirm() → transition() (calls; EXTRACTED)
- confirm() → validate_payload() (calls; EXTRACTED)
- confirm() → json (calls; EXTRACTED)
- Persist a validated server-generated command, never client-submitted data. → prepare() (rationale_for; EXTRACTED)
- Validate again and apply through the single weekly report writer. Return an… → confirm() (rationale_for; EXTRACTED)
- mount_recovery_routes() → submit_amendment() (contains; EXTRACTED)
- mount_recovery_routes() → submit_correction() (contains; EXTRACTED)
- report_amendment.py → submit() (contains; EXTRACTED)
- submit() → save() (calls; EXTRACTED)
- submit() → validate() (calls; EXTRACTED)
- submit() → stamp() (calls; EXTRACTED)
- submit() → options() (calls; EXTRACTED)
- submit() → _row() (calls; EXTRACTED)
- submit() → _event() (calls; EXTRACTED)
- submit() → amendment_note() (calls; EXTRACTED)
- submit() → hashlib (calls; EXTRACTED)
- ShelterChat() → confirm() (contains; EXTRACTED)
- confirm() → syncStatuses() (calls; EXTRACTED)
- confirm() → executeCommand() (calls; EXTRACTED)
- NoRedirect → HTTPRedirectHandler (inherits; EXTRACTED)
- Scenario → .confirm_draft() (method; EXTRACTED)
- .confirm_draft() → .request() (calls; EXTRACTED)
- .execute() → .confirm_draft() (calls; EXTRACTED)
- DialogueTests → .confirm() (method; EXTRACTED)
- .confirm() → .request() (calls; EXTRACTED)
- .test_manager_different_animals_keep_drafts() → .confirm() (calls; EXTRACTED)
- .test_manager_mixed_query_and_update() → .confirm() (calls; EXTRACTED)
- RecoveryTests → .submit() (method; EXTRACTED)
- RecoveryTests → .test_confirmation_with_medical_record_protected() (method; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/App.tsx — L105, L108, L121 (3 matches)
- frontend/src/components/animals/AnimalForm.tsx — L34, L49, L50, L51 (13 matches)
- frontend/src/components/common/CameraCapture.tsx — L93, L94, L96, L97 (7 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L25, L26, L27 (3 matches)
- frontend/src/components/common/DailyTimeline.tsx — L67, L80 (2 matches)
- frontend/src/components/common/NotificationCenter.tsx — L21, L22, L25, L32 (5 matches)
- frontend/src/components/common/ScheduleCalendar.tsx — L79, L86, L104, L105 (4 matches)
- frontend/src/components/common/ShelterChat.tsx — L140, L146, L149, L150 (14 matches)
- frontend/src/components/common/SmartPanels.tsx — L23, L36, L51, L78 (5 matches)
- frontend/src/pages/AgentEvaluation.tsx — L48 (1 matches)
- frontend/src/pages/AnimalCreate.tsx — L2 (1 matches)
- frontend/src/pages/AnimalDetail.tsx — L27, L33 (2 matches)
- frontend/src/pages/AnimalList.tsx — L17 (1 matches)
- frontend/src/pages/EvaluationPage.tsx — L30 (1 matches)
- frontend/src/pages/HealthPage.tsx — L27, L28 (2 matches)
- frontend/src/pages/ResourcePage.tsx — L189, L193, L199, L201 (51 matches)
- frontend/src/pages/StaffHome.tsx — L104, L110, L112, L113 (30 matches)
