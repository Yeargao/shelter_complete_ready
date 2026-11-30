# dialogue-state

Source SHA: `62e275de3131de49fce1299353e49b800a6a1a8e`

Matched 48 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- chat_drafts.py — `backend/chat_drafts.py:L1`
- cancel_session() — `backend/chat_drafts.py:L174`
- chat_page_context.py — `backend/chat_page_context.py:L1`
- dialogue_state.py — `backend/dialogue_state.py:L1`
- One parser for the exact preview and confirmation; no hidden slots. — `backend/chat_amendment.py:L57`
- _slot_text() — `backend/chat_amendment.py:L31`
- Only explicit result-slot answers; never resolve an entity here. — `backend/chat_semantic.py:L122`
- find_slot() — `backend/main.py:L824`
- eligible_slot() — `backend/main.py:L1010`
- slot() — `backend/weekly_schedule.py:L79`
- @radix-ui/react-slot@^1.1.0 — `frontend/package.json:L20`
- slotHeight() — `frontend/src/components/common/ScheduleCalendar.tsx:L43`
- @radix-ui/react-slot — `frontend/package.json:L20`
- .test_colloquial_cancel_is_session_only() — `tests/test_chat_report_drafts.py:L830`
- .test_cross_tab_supersession_and_idempotency() — `tests/test_chat_report_drafts.py:L367`
- .test_dialogue_state_metadata_and_expiry() — `tests/test_chat_report_drafts.py:L732`
- .test_draft_cannot_confirm_after_session_expiration() — `tests/test_chat_report_drafts.py:L712`
- .test_read_interruption_does_not_reclassify_retained_outcome_slot() — `tests/test_chat_report_drafts.py:L768`
- .test_read_interruption_resumes_natural_date_slot() — `tests/test_chat_report_drafts.py:L890`
- .test_same_session_concurrent_chat_rejects_stale_turn() — `tests/test_chat_report_drafts.py:L951`
- .test_wrong_user_session() — `tests/test_chat_report_drafts.py:L441`
- .test_assigned_child_amendment_releases_slot_without_deleting() — `tests/test_weekly_schedule.py:L626`
- .test_chat_live_queries_scopes_and_session_context() — `tests/test_weekly_schedule.py:L1121`
- clinical_hash() — `backend/chat_drafts.py:L76`
- confirm() — `backend/chat_drafts.py:L186`
- dump() — `backend/chat_drafts.py:L25`
- live_status() — `backend/chat_drafts.py:L115`
- load() — `backend/chat_drafts.py:L98`
- migrate() — `backend/chat_drafts.py:L28`
- now() — `backend/chat_drafts.py:L22`
- Payload — `backend/chat_drafts.py:L17`
- prepare() — `backend/chat_drafts.py:L132`
- Server-owned staff report drafts. All writes require caller-owned transactions. — `backend/chat_drafts.py:L1`
- Persist a validated server-generated command, never client-submitted data. — `backend/chat_drafts.py:L133`
- Validate again and apply through the single weekly report writer. Return an… — `backend/chat_drafts.py:L187`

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
- clinical_hash() → dump() (indirect_call; INFERRED)
- confirm() → live_status() (calls; EXTRACTED)
- live_status() → clinical_hash() (calls; EXTRACTED)
- live_status() → now() (calls; EXTRACTED)
- prepare() → clinical_hash() (calls; EXTRACTED)
- prepare() → dump() (calls; EXTRACTED)
- prepare() → live_status() (calls; EXTRACTED)
- prepare() → load() (calls; EXTRACTED)
- prepare() → now() (calls; EXTRACTED)
- Server-owned staff report drafts. All writes require caller-owned transactions. → chat_drafts.py (rationale_for; EXTRACTED)
- Persist a validated server-generated command, never client-submitted data. → prepare() (rationale_for; EXTRACTED)
- Validate again and apply through the single weekly report writer. Return an… → confirm() (rationale_for; EXTRACTED)
- eligible_slot() → find_slot() (calls; EXTRACTED)
- @radix-ui/react-slot@^1.1.0 → @radix-ui/react-slot (declares; EXTRACTED)
- chat_agent.py → chat_drafts.py (imports; EXTRACTED)
- chat_agent.py → chat_page_context.py (imports_from; EXTRACTED)
- chat_agent.py → dialogue_state.py (imports; EXTRACTED)
- cancel_reports() → cancel_session() (calls; EXTRACTED)
- chat() → cancel_session() (calls; EXTRACTED)
- chat() → live_status() (calls; EXTRACTED)
- chat() → load() (calls; EXTRACTED)
- chat() → prepare() (calls; EXTRACTED)
- report_draft() → confirm() (calls; EXTRACTED)
- report_draft() → load() (calls; EXTRACTED)
- chat_amendment.py → _slot_text() (contains; EXTRACTED)
- _parts() → _slot_text() (calls; EXTRACTED)
- One parser for the exact preview and confirmation; no hidden slots. → parse_canonical() (rationale_for; EXTRACTED)
- chat_drafts.py → care_workflow.py (imports; EXTRACTED)
- chat_drafts.py → statuses() (contains; EXTRACTED)
- chat_drafts.py → task() (contains; EXTRACTED)
