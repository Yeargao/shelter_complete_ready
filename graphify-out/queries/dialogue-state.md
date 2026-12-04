# dialogue-state

Source SHA: `7e12226d6fb478b2a5d28bad5f28579f7f20819c`

Matched 58 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- chat_drafts.py — `backend/chat_drafts.py:L1`
- cancel_session() — `backend/chat_drafts.py:L192`
- chat_page_context.py — `backend/chat_page_context.py:L1`
- dialogue_state.py — `backend/dialogue_state.py:L1`
- admin_action_session() — `backend/chat_agent.py:L310`
- checked_session_version() — `backend/chat_agent.py:L356`
- session_version() — `backend/chat_agent.py:L382`
- One parser for the exact preview and confirmation; no hidden slots. — `backend/chat_amendment.py:L57`
- _slot_text() — `backend/chat_amendment.py:L31`
- Only explicit result-slot answers; never resolve an entity here. — `backend/chat_semantic.py:L133`
- find_slot() — `backend/main.py:L760`
- eligible_slot() — `backend/main.py:L946`
- cancel_chat_session() — `backend/weekly_schedule.py:L1535`
- slot() — `backend/weekly_schedule.py:L120`
- validate_chat_session_version() — `backend/weekly_schedule.py:L1510`
- slotHeight() — `frontend/src/components/common/ScheduleCalendar.tsx:L43`
- .test_colloquial_cancel_is_session_only() — `tests/test_chat_report_drafts.py:L1622`
- .test_cross_tab_supersession_and_idempotency() — `tests/test_chat_report_drafts.py:L1105`
- .test_dialogue_state_metadata_and_expiry() — `tests/test_chat_report_drafts.py:L1517`
- .test_draft_cannot_confirm_after_session_expiration() — `tests/test_chat_report_drafts.py:L1497`
- .test_read_interruption_does_not_reclassify_retained_outcome_slot() — `tests/test_chat_report_drafts.py:L1553`
- .test_read_interruption_resumes_natural_date_slot() — `tests/test_chat_report_drafts.py:L1682`
- .test_same_session_concurrent_chat_rejects_stale_turn() — `tests/test_chat_report_drafts.py:L1743`
- .test_typed_correction_rechecks_snapshot_and_session_after_verified_read() — `tests/test_chat_report_drafts.py:L1982`
- .test_versioned_outcome_slot_rejects_aba_and_legacy_unbound_menu() — `tests/test_chat_report_drafts.py:L1013`
- .test_wrong_user_session() — `tests/test_chat_report_drafts.py:L1179`
- .test_assigned_child_amendment_releases_slot_without_deleting() — `tests/test_weekly_schedule.py:L675`
- .test_chat_live_queries_scopes_and_session_context() — `tests/test_weekly_schedule.py:L4491`
- .test_chat_schedule_preview_cancellation_and_session_version() — `tests/test_weekly_schedule.py:L3713`
- .test_chat_schedule_session_clear_is_login_scoped_and_session_expiry_rechecked() — `tests/test_weekly_schedule.py:L3854`
- clinical_hash() — `backend/chat_drafts.py:L91`
- confirm() — `backend/chat_drafts.py:L204`
- dump() — `backend/chat_drafts.py:L25`
- live_status() — `backend/chat_drafts.py:L130`
- load() — `backend/chat_drafts.py:L113`

## Edges
- session_version() → checked_session_version() (calls; EXTRACTED)
- chat_drafts.py → cancel_session() (contains; EXTRACTED)
- chat_drafts.py → clinical_hash() (contains; EXTRACTED)
- chat_drafts.py → confirm() (contains; EXTRACTED)
- chat_drafts.py → dump() (contains; EXTRACTED)
- chat_drafts.py → live_status() (contains; EXTRACTED)
- chat_drafts.py → load() (contains; EXTRACTED)
- clinical_hash() → dump() (indirect_call; INFERRED)
- confirm() → live_status() (calls; EXTRACTED)
- live_status() → clinical_hash() (calls; EXTRACTED)
- eligible_slot() → find_slot() (calls; EXTRACTED)
- chat_agent.py → admin_action_session() (contains; EXTRACTED)
- chat_agent.py → chat_drafts.py (imports; EXTRACTED)
- chat_agent.py → chat_page_context.py (imports_from; EXTRACTED)
- chat_agent.py → dialogue_state.py (imports; EXTRACTED)
- admin_action_session() → authorization_context() (calls; EXTRACTED)
- mount() → checked_session_version() (contains; EXTRACTED)
- action() → admin_action_session() (calls; EXTRACTED)
- cancel_reports() → cancel_session() (calls; EXTRACTED)
- chat() → cancel_session() (calls; EXTRACTED)
- chat() → live_status() (calls; EXTRACTED)
- chat() → load() (calls; EXTRACTED)
- extension_version() → checked_session_version() (calls; EXTRACTED)
- checked_session_version() → authorization_context() (calls; EXTRACTED)
- preview_admin_action() → admin_action_session() (calls; EXTRACTED)
- report_draft() → confirm() (calls; EXTRACTED)
- report_draft() → load() (calls; EXTRACTED)
- run_typed_read_plan() → checked_session_version() (calls; EXTRACTED)
- run_typed_read_plan() → session_version() (contains; EXTRACTED)
- session_version() → read_only_connection() (calls; EXTRACTED)
- chat_amendment.py → _slot_text() (contains; EXTRACTED)
- _parts() → _slot_text() (calls; EXTRACTED)
- One parser for the exact preview and confirmation; no hidden slots. → parse_canonical() (rationale_for; EXTRACTED)
- chat_drafts.py → care_workflow.py (imports; EXTRACTED)
- chat_drafts.py → migrate() (contains; EXTRACTED)
- chat_drafts.py → now() (contains; EXTRACTED)
- chat_drafts.py → Payload (contains; EXTRACTED)
- chat_drafts.py → prepare() (contains; EXTRACTED)
- chat_drafts.py → selected_task() (contains; EXTRACTED)
- chat_drafts.py → selection_ref() (contains; EXTRACTED)
