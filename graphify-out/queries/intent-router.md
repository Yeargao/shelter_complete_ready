# intent-router

Source SHA: `62e275de3131de49fce1299353e49b800a6a1a8e`

Matched 88 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- chat_agent.py — `backend/chat_agent.py:L1`
- chat_intent.py — `backend/chat_intent.py:L1`
- OperationEvent — `backend/chat_intent.py:L278`
- shelter_chat.py — `backend/shelter_chat.py:L1`
- test_chat_agent.py — `backend/test_chat_agent.py:L1`
- ActionInput — `backend/chat_agent.py:L282`
- AgentInput — `backend/chat_agent.py:L277`
- apply_action() — `backend/chat_agent.py:L230`
- describe_edit() — `backend/chat_agent.py:L173`
- draft() — `backend/chat_agent.py:L182`
- dump() — `backend/chat_agent.py:L42`
- migrate() — `backend/chat_agent.py:L111`
- _migrate() — `backend/chat_agent.py:L122`
- mount() — `backend/chat_agent.py:L297`
- action() — `backend/chat_agent.py:L1209`
- cancel_reports() — `backend/chat_agent.py:L1268`
- care_guide() — `backend/chat_agent.py:L309`
- chat() — `backend/chat_agent.py:L318`
- handled() — `backend/chat_agent.py:L321`
- evaluation() — `backend/chat_agent.py:L1282`
- message() — `backend/chat_agent.py:L307`
- report_draft() — `backend/chat_agent.py:L1234`
- statuses() — `backend/chat_agent.py:L1287`
- turn() — `backend/chat_agent.py:L302`
- normalize_date() — `backend/chat_agent.py:L45`
- parse_edit() — `backend/chat_agent.py:L67`
- put() — `backend/chat_agent.py:L75`
- Local-first agent: explicit drafts, role-scoped reads and transactional… — `backend/chat_agent.py:L1`
- Only explicit assertions become drafts, never questions or invented dates. — `backend/chat_agent.py:L68`
- read_only_connection() — `backend/chat_agent.py:L287`
- resolve() — `backend/chat_agent.py:L152`
- restore_medical() — `backend/chat_agent.py:L211`
- snapshot() — `backend/chat_agent.py:L143`
- stamp() — `backend/chat_agent.py:L40`
- today() — `backend/chat_agent.py:L38`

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
