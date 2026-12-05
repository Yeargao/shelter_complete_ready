# intent-router

Source SHA: `e4fc82eb69b252f8690eb4182b703cc9785a9a82`

Matched 107 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- chat_agent.py — `backend/chat_agent.py:L1`
- chat_intent.py — `backend/chat_intent.py:L1`
- OperationEvent — `backend/chat_intent.py:L337`
- shelter_chat.py — `backend/shelter_chat.py:L1`
- test_chat_agent.py — `backend/test_chat_agent.py:L1`
- ActionInput — `backend/chat_agent.py:L301`
- admin_action_preview_state() — `backend/chat_agent.py:L317`
- admin_action_projection() — `backend/chat_agent.py:L328`
- admin_action_session() — `backend/chat_agent.py:L311`
- AdminActionInput — `backend/chat_agent.py:L305`
- AdminPreviewInput — `backend/chat_agent.py:L308`
- AgentInput — `backend/chat_agent.py:L296`
- apply_action() — `backend/chat_agent.py:L245`
- describe_edit() — `backend/chat_agent.py:L188`
- draft() — `backend/chat_agent.py:L197`
- dump() — `backend/chat_agent.py:L57`
- explicit_report_task_ids() — `backend/chat_agent.py:L41`
- migrate() — `backend/chat_agent.py:L126`
- _migrate() — `backend/chat_agent.py:L137`
- mount() — `backend/chat_agent.py:L345`
- action() — `backend/chat_agent.py:L1606`
- cancel_reports() — `backend/chat_agent.py:L1671`
- cancel_schedule_previews() — `backend/chat_agent.py:L1574`
- care_guide() — `backend/chat_agent.py:L500`
- chat() — `backend/chat_agent.py:L509`
- extension_answer() — `backend/chat_agent.py:L538`
- extension_version() — `backend/chat_agent.py:L532`
- handled() — `backend/chat_agent.py:L512`
- checked_session_version() — `backend/chat_agent.py:L357`
- evaluation() — `backend/chat_agent.py:L1685`
- message() — `backend/chat_agent.py:L355`
- preview_admin_action() — `backend/chat_agent.py:L1582`
- report_draft() — `backend/chat_agent.py:L1637`
- run_typed_read_plan() — `backend/chat_agent.py:L371`
- session_version() — `backend/chat_agent.py:L383`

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
