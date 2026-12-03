# intent-router

Source SHA: `3bdfdf49d63031507517e5c5229d9622a59c1cf6`

Matched 107 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- chat_agent.py — `backend/chat_agent.py:L1`
- chat_intent.py — `backend/chat_intent.py:L1`
- OperationEvent — `backend/chat_intent.py:L337`
- shelter_chat.py — `backend/shelter_chat.py:L1`
- test_chat_agent.py — `backend/test_chat_agent.py:L1`
- ActionInput — `backend/chat_agent.py:L300`
- admin_action_preview_state() — `backend/chat_agent.py:L316`
- admin_action_projection() — `backend/chat_agent.py:L327`
- admin_action_session() — `backend/chat_agent.py:L310`
- AdminActionInput — `backend/chat_agent.py:L304`
- AdminPreviewInput — `backend/chat_agent.py:L307`
- AgentInput — `backend/chat_agent.py:L295`
- apply_action() — `backend/chat_agent.py:L244`
- describe_edit() — `backend/chat_agent.py:L187`
- draft() — `backend/chat_agent.py:L196`
- dump() — `backend/chat_agent.py:L56`
- explicit_report_task_ids() — `backend/chat_agent.py:L40`
- migrate() — `backend/chat_agent.py:L125`
- _migrate() — `backend/chat_agent.py:L136`
- mount() — `backend/chat_agent.py:L344`
- action() — `backend/chat_agent.py:L1554`
- cancel_reports() — `backend/chat_agent.py:L1619`
- cancel_schedule_previews() — `backend/chat_agent.py:L1522`
- care_guide() — `backend/chat_agent.py:L499`
- chat() — `backend/chat_agent.py:L508`
- extension_answer() — `backend/chat_agent.py:L537`
- extension_version() — `backend/chat_agent.py:L531`
- handled() — `backend/chat_agent.py:L511`
- checked_session_version() — `backend/chat_agent.py:L356`
- evaluation() — `backend/chat_agent.py:L1633`
- message() — `backend/chat_agent.py:L354`
- preview_admin_action() — `backend/chat_agent.py:L1530`
- report_draft() — `backend/chat_agent.py:L1585`
- run_typed_read_plan() — `backend/chat_agent.py:L370`
- session_version() — `backend/chat_agent.py:L382`

## Edges
- chat_agent.py → ActionInput (contains; EXTRACTED)
- chat_agent.py → admin_action_preview_state() (contains; EXTRACTED)
- chat_agent.py → admin_action_projection() (contains; EXTRACTED)
- chat_agent.py → admin_action_session() (contains; EXTRACTED)
- chat_agent.py → AdminActionInput (contains; EXTRACTED)
- chat_agent.py → AdminPreviewInput (contains; EXTRACTED)
- chat_agent.py → AgentInput (contains; EXTRACTED)
- chat_agent.py → apply_action() (contains; EXTRACTED)
- chat_agent.py → describe_edit() (contains; EXTRACTED)
- chat_agent.py → draft() (contains; EXTRACTED)
- chat_agent.py → dump() (contains; EXTRACTED)
- chat_agent.py → explicit_report_task_ids() (contains; EXTRACTED)
- chat_agent.py → migrate() (contains; EXTRACTED)
- chat_agent.py → _migrate() (contains; EXTRACTED)
- chat_agent.py → mount() (contains; EXTRACTED)
- chat_agent.py → chat_intent.py (imports; EXTRACTED)
- chat_agent.py → shelter_chat.py (imports_from; EXTRACTED)
- admin_action_preview_state() → dump() (calls; EXTRACTED)
- AdminActionInput → ActionInput (inherits; EXTRACTED)
- apply_action() → dump() (calls; EXTRACTED)
- draft() → describe_edit() (calls; EXTRACTED)
- draft() → dump() (calls; EXTRACTED)
- migrate() → _migrate() (calls; EXTRACTED)
- mount() → migrate() (calls; EXTRACTED)
- mount() → action() (contains; EXTRACTED)
- mount() → cancel_reports() (contains; EXTRACTED)
- mount() → cancel_schedule_previews() (contains; EXTRACTED)
- mount() → care_guide() (contains; EXTRACTED)
- mount() → chat() (contains; EXTRACTED)
- mount() → checked_session_version() (contains; EXTRACTED)
- mount() → evaluation() (contains; EXTRACTED)
- mount() → message() (contains; EXTRACTED)
- mount() → preview_admin_action() (contains; EXTRACTED)
- mount() → report_draft() (contains; EXTRACTED)
- mount() → run_typed_read_plan() (contains; EXTRACTED)
- action() → admin_action_preview_state() (calls; EXTRACTED)
- action() → admin_action_session() (calls; EXTRACTED)
- action() → apply_action() (calls; EXTRACTED)
- action() → migrate() (calls; EXTRACTED)
- chat() → draft() (calls; EXTRACTED)
