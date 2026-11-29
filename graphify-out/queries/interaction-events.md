# interaction-events

Source SHA: `8c2c91931746a0469b2f7ad450c1f4945551f33c`

Matched 17 nodes; showing 17 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- confirm() — `backend/chat_drafts.py:L175`
- Persist a validated server-generated command, never client-submitted data. — `backend/chat_drafts.py:L132`
- confirm() — `frontend/src/components/common/ShelterChat.tsx:L95`
- .confirm_draft() — `tests/run_hybrid_scenarios.py:L124`
- .confirm() — `tests/test_agent_live_api.py:L64`
- .submit() — `tests/test_care_workflow_dialogue.py:L29`
- .test_concurrent_cancel_and_confirm_linearizable() — `tests/test_chat_report_drafts.py:L230`
- .test_concurrent_confirmation_single_effect() — `tests/test_chat_report_drafts.py:L218`
- .test_draft_cancel_and_unconfirmed_write() — `tests/test_chat_report_drafts.py:L173`
- .test_draft_cannot_confirm_after_new_login() — `tests/test_chat_report_drafts.py:L458`
- .test_draft_cannot_confirm_after_session_expiration() — `tests/test_chat_report_drafts.py:L464`
- .test_read_interruption_retains_confirming_draft() — `tests/test_chat_report_drafts.py:L580`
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
