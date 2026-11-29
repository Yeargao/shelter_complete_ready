# interaction-events

Source SHA: `ada0488922e1fe36f397e9e51c71eba0a19a04e5`

Matched 17 nodes; showing 17 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- confirm() — `backend/chat_drafts.py:L175`
- Persist a validated server-generated command, never client-submitted data. — `backend/chat_drafts.py:L132`
- confirm() — `frontend/src/components/common/ShelterChat.tsx:L95`
- .confirm_draft() — `tests/run_hybrid_scenarios.py:L124`
- .confirm() — `tests/test_agent_live_api.py:L64`
- .submit() — `tests/test_care_workflow_dialogue.py:L29`
- .test_concurrent_cancel_and_confirm_linearizable() — `tests/test_chat_report_drafts.py:L293`
- .test_concurrent_confirmation_single_effect() — `tests/test_chat_report_drafts.py:L281`
- .test_draft_cancel_and_unconfirmed_write() — `tests/test_chat_report_drafts.py:L236`
- .test_draft_cannot_confirm_after_new_login() — `tests/test_chat_report_drafts.py:L521`
- .test_draft_cannot_confirm_after_session_expiration() — `tests/test_chat_report_drafts.py:L527`
- .test_read_interruption_retains_confirming_draft() — `tests/test_chat_report_drafts.py:L643`
- .test_e2e_06_confirm_exactly_one_report() — `tests/test_chatbot_browser_acceptance.py:L191`
- .test_e2e_17_mobile_chat_layout_and_confirmation() — `tests/test_chatbot_browser_acceptance.py:L381`
- .test_two_roles_cancel_and_confirm_report() — `tests/test_chatbot_browser_acceptance.py:L396`
- .test_preview_and_confirmed_reset_preserve_business_data() — `tests/test_task_demo_reset.py:L16`
- Exercise the official preview + confirmation path, preserving policy assertions. — `tests/test_weekly_schedule.py:L70`

## Edges
- report_draft() → confirm() (calls; EXTRACTED)
- chat_drafts.py → confirm() (contains; EXTRACTED)
- confirm() → display_label() (calls; EXTRACTED)
- confirm() → live_status() (calls; EXTRACTED)
- confirm() → task() (calls; EXTRACTED)
- confirm() → transition() (calls; EXTRACTED)
- confirm() → validate_payload() (calls; EXTRACTED)
- confirm() → json (calls; EXTRACTED)
- Persist a validated server-generated command, never client-submitted data. → prepare() (rationale_for; EXTRACTED)
- Validate again and apply through the single weekly report writer. Return an… → confirm() (rationale_for; EXTRACTED)
- ShelterChat() → confirm() (contains; EXTRACTED)
- confirm() → syncStatuses() (calls; EXTRACTED)
- confirm() → executeCommand() (calls; EXTRACTED)
- Scenario → .confirm_draft() (method; EXTRACTED)
- .confirm_draft() → .request() (calls; EXTRACTED)
- .execute() → .confirm_draft() (calls; EXTRACTED)
- DialogueTests → .confirm() (method; EXTRACTED)
- .confirm() → .request() (calls; EXTRACTED)
- .test_manager_different_animals_keep_drafts() → .confirm() (calls; EXTRACTED)
- .test_manager_mixed_query_and_update() → .confirm() (calls; EXTRACTED)
- CareDialogueTests → .submit() (method; EXTRACTED)
- .test_all_outcome_branches() → .submit() (calls; EXTRACTED)
- .test_continuous_vaccine_and_deworm_journeys() → .submit() (calls; EXTRACTED)
- .test_novice_scoped_followup() → .submit() (calls; EXTRACTED)
- .test_surgery_update_postoperative_chain() → .submit() (calls; EXTRACTED)
- DraftTests → .test_concurrent_cancel_and_confirm_linearizable() (method; EXTRACTED)
- DraftTests → .test_concurrent_confirmation_single_effect() (method; EXTRACTED)
- DraftTests → .test_draft_cancel_and_unconfirmed_write() (method; EXTRACTED)
- DraftTests → .test_draft_cannot_confirm_after_new_login() (method; EXTRACTED)
- DraftTests → .test_draft_cannot_confirm_after_session_expiration() (method; EXTRACTED)
- DraftTests → .test_read_interruption_retains_confirming_draft() (method; EXTRACTED)
- .test_concurrent_cancel_and_confirm_linearizable() → .make() (calls; EXTRACTED)
- .test_concurrent_cancel_and_confirm_linearizable() → .no_report() (calls; EXTRACTED)
- .test_concurrent_cancel_and_confirm_linearizable() → .simultaneous_decisions() (calls; EXTRACTED)
- .test_concurrent_cancel_and_confirm_linearizable() → .status() (calls; EXTRACTED)
- .test_concurrent_confirmation_single_effect() → .make() (calls; EXTRACTED)
- .test_concurrent_confirmation_single_effect() → .simultaneous_decisions() (calls; EXTRACTED)
- .test_concurrent_confirmation_single_effect() → .status() (calls; EXTRACTED)
- .test_draft_cancel_and_unconfirmed_write() → .action() (calls; EXTRACTED)
- .test_draft_cancel_and_unconfirmed_write() → .make() (calls; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/App.tsx — L78, L81, L95 (3 matches)
- frontend/src/components/animals/AnimalForm.tsx — L33, L47, L48, L49 (13 matches)
- frontend/src/components/common/CameraCapture.tsx — L89, L90, L92, L93 (7 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L25, L26, L27 (3 matches)
- frontend/src/components/common/DailyTimeline.tsx — L67, L80 (2 matches)
- frontend/src/components/common/ScheduleCalendar.tsx — L63, L64, L82, L83 (4 matches)
- frontend/src/components/common/ShelterChat.tsx — L123, L129, L132, L133 (13 matches)
- frontend/src/components/common/SmartPanels.tsx — L23, L36, L51, L78 (5 matches)
- frontend/src/pages/AgentEvaluation.tsx — L17 (1 matches)
- frontend/src/pages/AnimalCreate.tsx — L2 (1 matches)
- frontend/src/pages/AnimalDetail.tsx — L27, L33 (2 matches)
- frontend/src/pages/AnimalList.tsx — L12 (1 matches)
- frontend/src/pages/EvaluationPage.tsx — L30 (1 matches)
- frontend/src/pages/HealthPage.tsx — L25, L26 (2 matches)
- frontend/src/pages/ResourcePage.tsx — L134, L136, L140, L142 (44 matches)
- frontend/src/pages/StaffHome.tsx — L106, L114, L115, L117 (28 matches)
