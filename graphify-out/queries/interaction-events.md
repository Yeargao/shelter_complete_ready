# interaction-events

Source SHA: `de0bdd3d9532f0101a401b7b38bc188e399a5374`

Matched 64 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- .test_chat_amendment_confirmation_submits_request_only() — `tests/test_chat_report_drafts.py:L1376`
- TouchDragHandle.tsx — `frontend/src/components/common/TouchDragHandle.tsx:L1`
- TouchDragHandle() — `frontend/src/components/common/TouchDragHandle.tsx:L8`
- handled() — `backend/chat_agent.py:L512`
- One parser for the exact preview and confirmation; no hidden slots. — `backend/chat_amendment.py:L57`
- confirm() — `backend/chat_drafts.py:L204`
- Persist a validated server-generated command, never client-submitted data. — `backend/chat_drafts.py:L148`
- Receipt for the actual returned transaction result, after handler exit. — `backend/chat_telemetry.py:L40`
- Summarize observable handler results, not hidden model reasoning. This is a… — `backend/chat_telemetry.py:L88`
- submit_amendment() — `backend/recovery_routes.py:L59`
- submit_correction() — `backend/recovery_routes.py:L143`
- submit() — `backend/report_amendment.py:L161`
- confirm() — `frontend/src/components/common/ShelterChat.tsx:L170`
- confirmSetting() — `frontend/src/pages/ResourcePage.tsx:L202`
- submitMove() — `frontend/src/pages/ResourcePage.tsx:L141`
- HTTPRedirectHandler — `:`
- .confirm_draft() — `tests/run_hybrid_scenarios.py:L129`
- .confirm() — `tests/test_agent_live_api.py:L64`
- .submit() — `tests/test_care_recovery.py:L39`
- .test_confirmation_with_medical_record_protected() — `tests/test_care_recovery.py:L135`
- .submit() — `tests/test_care_workflow_dialogue.py:L29`
- submit() — `tests/test_chat_report_drafts.py:L532`
- .test_admin_rule_receipts_share_preview_and_confirmation_validators() — `tests/test_chat_report_drafts.py:L416`
- .test_amendment_chat_confirmation_same_user_new_login_is_rejected() — `tests/test_chat_report_drafts.py:L1484`
- .test_chat_amendment_clinical_date_and_evidence_are_confirmation_bound() — `tests/test_chat_report_drafts.py:L1421`
- .test_chat_amendment_confirmation_invalid_after_dialogue_change() — `tests/test_chat_report_drafts.py:L1450`
- .test_concurrent_cancel_and_confirm_linearizable() — `tests/test_chat_report_drafts.py:L1147`
- .test_concurrent_confirmation_single_effect() — `tests/test_chat_report_drafts.py:L1135`
- .test_confirmation_receipt_correlates_without_raw_identifier() — `tests/test_chat_report_drafts.py:L2225`
- .test_draft_cancel_and_unconfirmed_write() — `tests/test_chat_report_drafts.py:L1090`
- .test_draft_cannot_confirm_after_new_login() — `tests/test_chat_report_drafts.py:L1491`
- .test_draft_cannot_confirm_after_session_expiration() — `tests/test_chat_report_drafts.py:L1497`
- .test_read_interruption_retains_confirming_draft() — `tests/test_chat_report_drafts.py:L1725`
- .test_report_confirmation_receipt_uses_actual_date_rule_without_identifiers() — `tests/test_chat_report_drafts.py:L2243`
- .submit_amendment_ui() — `tests/test_chatbot_browser_acceptance.py:L749`

## Edges
- TouchDragHandle.tsx → TouchDragHandle() (contains; EXTRACTED)
- .test_confirmation_with_medical_record_protected() → .submit() (calls; EXTRACTED)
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
- Receipt for the actual returned transaction result, after handler exit. → decision_endpoint() (rationale_for; EXTRACTED)
- Summarize observable handler results, not hidden model reasoning. This is a… → decision_trace() (rationale_for; EXTRACTED)
- mount_recovery_routes() → submit_amendment() (contains; EXTRACTED)
- mount_recovery_routes() → submit_correction() (contains; EXTRACTED)
- submit_amendment() → new_local_photo_writes() (calls; EXTRACTED)
- report_amendment.py → submit() (contains; EXTRACTED)
- submit() → validate() (calls; EXTRACTED)
- submit() → stamp() (calls; EXTRACTED)
- submit() → options() (calls; EXTRACTED)
- submit() → _row() (calls; EXTRACTED)
- submit() → _event() (calls; EXTRACTED)
- submit() → amendment_note() (calls; EXTRACTED)
- submit() → hashlib (calls; EXTRACTED)
- ScheduleCalendar.tsx → TouchDragHandle.tsx (imports_from; EXTRACTED)
- ScheduleCalendar.tsx → TouchDragHandle() (imports; EXTRACTED)
- ScheduleCalendar() → TouchDragHandle() (calls; EXTRACTED)
- ShelterChat() → confirm() (contains; EXTRACTED)
- confirm() → syncStatuses() (calls; EXTRACTED)
- confirm() → executeCommand() (calls; EXTRACTED)
- TouchDragHandle.tsx → TouchDrag (contains; EXTRACTED)
- TouchDragHandle.tsx → TouchSlot (contains; EXTRACTED)
- TouchDragHandle.tsx → react (imports_from; EXTRACTED)
- TouchDragHandle() → clear() (contains; EXTRACTED)
- TouchDragHandle() → down() (contains; EXTRACTED)
- TouchDragHandle() → finish() (contains; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/App.tsx — L106, L109, L122 (3 matches)
- frontend/src/components/animals/AnimalForm.tsx — L34, L49, L50, L51 (13 matches)
- frontend/src/components/common/CameraCapture.tsx — L96, L97, L99, L100 (7 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L25, L26, L27 (3 matches)
- frontend/src/components/common/DailyTimeline.tsx — L67, L80 (2 matches)
- frontend/src/components/common/LeaveEditor.tsx — L18, L20, L22, L23 (7 matches)
- frontend/src/components/common/NotificationCenter.tsx — L21, L22, L25, L32 (5 matches)
- frontend/src/components/common/ScheduleCalendar.tsx — L83, L90, L108, L109 (4 matches)
- frontend/src/components/common/ShelterChat.tsx — L69, L71, L72, L219 (17 matches)
- frontend/src/components/common/SmartPanels.tsx — L23, L36, L51, L78 (5 matches)
- frontend/src/components/common/TouchDragHandle.tsx — L47 (1 matches)
- frontend/src/pages/AdoptionPage.tsx — L21, L34, L36, L40 (6 matches)
- frontend/src/pages/AnimalCreate.tsx — L2 (1 matches)
- frontend/src/pages/AnimalDetail.tsx — L27, L33 (2 matches)
- frontend/src/pages/AnimalList.tsx — L17 (1 matches)
- frontend/src/pages/HealthPage.tsx — L27, L28 (2 matches)
- frontend/src/pages/ResourcePage.tsx — L40, L50, L291, L292 (70 matches)
- frontend/src/pages/StaffHome.tsx — L108, L114, L116, L117 (30 matches)
