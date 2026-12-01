# intent-router

Source SHA: `f99321b579ae253d72d7e80b3ed70a5177595a9c`

Matched 87 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- chat_agent.py — `backend/chat_agent.py:L1`
- chat_intent.py — `backend/chat_intent.py:L1`
- OperationEvent — `backend/chat_intent.py:L278`
- shelter_chat.py — `backend/shelter_chat.py:L1`
- test_chat_agent.py — `backend/test_chat_agent.py:L1`
- ActionInput — `backend/chat_agent.py:L281`
- AgentInput — `backend/chat_agent.py:L276`
- apply_action() — `backend/chat_agent.py:L229`
- describe_edit() — `backend/chat_agent.py:L172`
- draft() — `backend/chat_agent.py:L181`
- dump() — `backend/chat_agent.py:L41`
- migrate() — `backend/chat_agent.py:L110`
- _migrate() — `backend/chat_agent.py:L121`
- mount() — `backend/chat_agent.py:L296`
- action() — `backend/chat_agent.py:L1208`
- cancel_reports() — `backend/chat_agent.py:L1267`
- care_guide() — `backend/chat_agent.py:L308`
- chat() — `backend/chat_agent.py:L317`
- handled() — `backend/chat_agent.py:L320`
- evaluation() — `backend/chat_agent.py:L1281`
- message() — `backend/chat_agent.py:L306`
- report_draft() — `backend/chat_agent.py:L1233`
- statuses() — `backend/chat_agent.py:L1286`
- turn() — `backend/chat_agent.py:L301`
- normalize_date() — `backend/chat_agent.py:L44`
- parse_edit() — `backend/chat_agent.py:L66`
- put() — `backend/chat_agent.py:L74`
- Local-first agent: explicit drafts, role-scoped reads and transactional… — `backend/chat_agent.py:L1`
- Only explicit assertions become drafts, never questions or invented dates. — `backend/chat_agent.py:L67`
- read_only_connection() — `backend/chat_agent.py:L286`
- resolve() — `backend/chat_agent.py:L151`
- restore_medical() — `backend/chat_agent.py:L210`
- snapshot() — `backend/chat_agent.py:L142`
- stamp() — `backend/chat_agent.py:L39`
- today() — `backend/chat_agent.py:L37`

## Edges
- chat_agent.py → ActionInput (contains; EXTRACTED)
- chat_agent.py → AgentInput (contains; EXTRACTED)
- chat_agent.py → apply_action() (contains; EXTRACTED)
- chat_agent.py → describe_edit() (contains; EXTRACTED)
- chat_agent.py → draft() (contains; EXTRACTED)
- chat_agent.py → dump() (contains; EXTRACTED)
- chat_agent.py → migrate() (contains; EXTRACTED)
- chat_agent.py → _migrate() (contains; EXTRACTED)
- chat_agent.py → mount() (contains; EXTRACTED)
- chat_agent.py → normalize_date() (contains; EXTRACTED)
- chat_agent.py → parse_edit() (contains; EXTRACTED)
- chat_agent.py → read_only_connection() (contains; EXTRACTED)
- chat_agent.py → resolve() (contains; EXTRACTED)
- chat_agent.py → restore_medical() (contains; EXTRACTED)
- chat_agent.py → snapshot() (contains; EXTRACTED)
- chat_agent.py → stamp() (contains; EXTRACTED)
- chat_agent.py → today() (contains; EXTRACTED)
- chat_agent.py → chat_intent.py (imports; EXTRACTED)
- chat_agent.py → shelter_chat.py (imports_from; EXTRACTED)
- apply_action() → dump() (calls; EXTRACTED)
- apply_action() → restore_medical() (calls; EXTRACTED)
- apply_action() → snapshot() (calls; EXTRACTED)
- apply_action() → stamp() (calls; EXTRACTED)
- draft() → describe_edit() (calls; EXTRACTED)
- draft() → dump() (calls; EXTRACTED)
- draft() → snapshot() (calls; EXTRACTED)
- draft() → stamp() (calls; EXTRACTED)
- migrate() → _migrate() (calls; EXTRACTED)
- mount() → migrate() (calls; EXTRACTED)
- mount() → action() (contains; EXTRACTED)
- mount() → cancel_reports() (contains; EXTRACTED)
- mount() → care_guide() (contains; EXTRACTED)
- mount() → chat() (contains; EXTRACTED)
- mount() → evaluation() (contains; EXTRACTED)
- mount() → message() (contains; EXTRACTED)
- mount() → report_draft() (contains; EXTRACTED)
- mount() → statuses() (contains; EXTRACTED)
- mount() → turn() (contains; EXTRACTED)
- action() → apply_action() (calls; EXTRACTED)
- action() → migrate() (calls; EXTRACTED)
