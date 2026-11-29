# dialogue-state

Source SHA: `2e70a6fd1383fe923070b869433e510342f409a9`

Matched 45 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- chat_drafts.py — `backend/chat_drafts.py:L1`
- cancel_session() — `backend/chat_drafts.py:L163`
- chat_page_context.py — `backend/chat_page_context.py:L1`
- dialogue_state.py — `backend/dialogue_state.py:L1`
- Only explicit result-slot answers; never resolve an entity here. — `backend/chat_semantic.py:L108`
- find_slot() — `backend/main.py:L819`
- eligible_slot() — `backend/main.py:L1005`
- slot() — `backend/weekly_schedule.py:L78`
- @radix-ui/react-slot@^1.1.0 — `frontend/package.json:L20`
- slotHeight() — `frontend/src/components/common/ScheduleCalendar.tsx:L38`
- @radix-ui/react-slot — `frontend/package.json:L20`
- .test_colloquial_cancel_is_session_only() — `tests/test_chat_report_drafts.py:L648`
- .test_cross_tab_supersession_and_idempotency() — `tests/test_chat_report_drafts.py:L271`
- .test_dialogue_state_metadata_and_expiry() — `tests/test_chat_report_drafts.py:L567`
- .test_draft_cannot_confirm_after_session_expiration() — `tests/test_chat_report_drafts.py:L547`
- .test_read_interruption_does_not_reclassify_retained_outcome_slot() — `tests/test_chat_report_drafts.py:L603`
- .test_read_interruption_resumes_natural_date_slot() — `tests/test_chat_report_drafts.py:L708`
- .test_same_session_concurrent_chat_rejects_stale_turn() — `tests/test_chat_report_drafts.py:L769`
- .test_wrong_user_session() — `tests/test_chat_report_drafts.py:L345`
- .test_chat_live_queries_scopes_and_session_context() — `tests/test_weekly_schedule.py:L645`
- clinical_hash() — `backend/chat_drafts.py:L75`
- confirm() — `backend/chat_drafts.py:L175`
- dump() — `backend/chat_drafts.py:L24`
- live_status() — `backend/chat_drafts.py:L114`
- load() — `backend/chat_drafts.py:L97`
- migrate() — `backend/chat_drafts.py:L27`
- now() — `backend/chat_drafts.py:L21`
- Payload — `backend/chat_drafts.py:L16`
- prepare() — `backend/chat_drafts.py:L131`
- Server-owned staff report drafts. All writes require caller-owned transactions. — `backend/chat_drafts.py:L1`
- Persist a validated server-generated command, never client-submitted data. — `backend/chat_drafts.py:L132`
- Validate again and apply through the single weekly report writer. Return an… — `backend/chat_drafts.py:L176`
- statuses() — `backend/chat_drafts.py:L170`
- task() — `backend/chat_drafts.py:L55`
- transition() — `backend/chat_drafts.py:L103`

## Edges
- chat_drafts.py → cancel_session() (contains; EXTRACTED)
- chat_drafts.py → clinical_hash() (contains; EXTRACTED)
- chat_drafts.py → confirm() (contains; EXTRACTED)
- chat_drafts.py → dump() (contains; EXTRACTED)
- chat_drafts.py → live_status() (contains; EXTRACTED)
- chat_drafts.py → load() (contains; EXTRACTED)
- chat_drafts.py → migrate() (contains; EXTRACTED)
- chat_drafts.py → now() (contains; EXTRACTED)
- chat_drafts.py → Payload (contains; EXTRACTED)
- chat_drafts.py → prepare() (contains; EXTRACTED)
- chat_drafts.py → statuses() (contains; EXTRACTED)
- chat_drafts.py → task() (contains; EXTRACTED)
- chat_drafts.py → transition() (contains; EXTRACTED)
- cancel_session() → transition() (calls; EXTRACTED)
- clinical_hash() → dump() (indirect_call; INFERRED)
- confirm() → live_status() (calls; EXTRACTED)
- confirm() → task() (calls; EXTRACTED)
- confirm() → transition() (calls; EXTRACTED)
- live_status() → clinical_hash() (calls; EXTRACTED)
- live_status() → now() (calls; EXTRACTED)
- live_status() → task() (calls; EXTRACTED)
- live_status() → transition() (calls; EXTRACTED)
- prepare() → clinical_hash() (calls; EXTRACTED)
- prepare() → dump() (calls; EXTRACTED)
- prepare() → live_status() (calls; EXTRACTED)
- prepare() → load() (calls; EXTRACTED)
- prepare() → now() (calls; EXTRACTED)
- prepare() → task() (calls; EXTRACTED)
- prepare() → transition() (calls; EXTRACTED)
- Server-owned staff report drafts. All writes require caller-owned transactions. → chat_drafts.py (rationale_for; EXTRACTED)
- Persist a validated server-generated command, never client-submitted data. → prepare() (rationale_for; EXTRACTED)
- Validate again and apply through the single weekly report writer. Return an… → confirm() (rationale_for; EXTRACTED)
- statuses() → live_status() (calls; EXTRACTED)
- transition() → dump() (calls; EXTRACTED)
- transition() → now() (calls; EXTRACTED)
- eligible_slot() → find_slot() (calls; EXTRACTED)
- @radix-ui/react-slot@^1.1.0 → @radix-ui/react-slot (declares; EXTRACTED)
- chat_agent.py → chat_drafts.py (imports; EXTRACTED)
- chat_agent.py → chat_page_context.py (imports_from; EXTRACTED)
- chat_agent.py → dialogue_state.py (imports; EXTRACTED)
