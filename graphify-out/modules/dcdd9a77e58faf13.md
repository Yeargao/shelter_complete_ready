# backend/chat_agent.py

Source SHA: `f99321b579ae253d72d7e80b3ed70a5177595a9c`

## Purpose
Authenticated agent orchestration, drafts, state transitions and confirmation endpoints.

## Modification constraints
Preserve CAS, role validation, draft ownership and atomic writes; do not execute model suggestions.

## Entry points and symbols
- chat_agent.py — `backend/chat_agent.py:L1`
- Local-first agent: explicit drafts, role-scoped reads and transactional… — `backend/chat_agent.py:L1`
- migrate() — `backend/chat_agent.py:L110`
- action() — `backend/chat_agent.py:L1208`
- _migrate() — `backend/chat_agent.py:L121`
- report_draft() — `backend/chat_agent.py:L1233`
- cancel_reports() — `backend/chat_agent.py:L1267`
- evaluation() — `backend/chat_agent.py:L1281`
- statuses() — `backend/chat_agent.py:L1286`
- snapshot() — `backend/chat_agent.py:L142`
- resolve() — `backend/chat_agent.py:L151`
- describe_edit() — `backend/chat_agent.py:L172`
- draft() — `backend/chat_agent.py:L181`
- restore_medical() — `backend/chat_agent.py:L210`
- apply_action() — `backend/chat_agent.py:L229`
- AgentInput — `backend/chat_agent.py:L276`
- ActionInput — `backend/chat_agent.py:L281`
- read_only_connection() — `backend/chat_agent.py:L286`
- mount() — `backend/chat_agent.py:L296`
- turn() — `backend/chat_agent.py:L301`
- message() — `backend/chat_agent.py:L306`
- care_guide() — `backend/chat_agent.py:L308`
- chat() — `backend/chat_agent.py:L317`
- handled() — `backend/chat_agent.py:L320`
- today() — `backend/chat_agent.py:L37`
- stamp() — `backend/chat_agent.py:L39`
- dump() — `backend/chat_agent.py:L41`
- normalize_date() — `backend/chat_agent.py:L44`
- parse_edit() — `backend/chat_agent.py:L66`
- Only explicit assertions become drafts, never questions or invented dates. — `backend/chat_agent.py:L67`
- put() — `backend/chat_agent.py:L74`

## Cross-module dependency leads
- in: `backend/agent_evaluation.py` (calls)
- in: `backend/agent_evaluation.py` (imports)
- in: `backend/main.py` (references)
- in: `backend/test_chat_agent.py` (calls)
- in: `backend/test_chat_agent.py` (imports)
- in: `backend/weekly_schedule.py` (calls)
- in: `backend/weekly_schedule.py` (imports)
- out: `backend/agent_evaluation.py` (calls)
- out: `backend/agent_evaluation.py` (imports)
- out: `backend/care_dialogue.py` (calls)
- out: `backend/care_dialogue.py` (imports)
- out: `backend/care_workflow.py` (calls)
- out: `backend/care_workflow.py` (imports)
- out: `backend/chat_drafts.py` (calls)
- out: `backend/chat_drafts.py` (imports)
- out: `backend/chat_intent.py` (calls)
- out: `backend/chat_intent.py` (imports)
- out: `backend/chat_page_context.py` (calls)
- out: `backend/chat_page_context.py` (imports)
- out: `backend/chat_page_context.py` (imports_from)
- out: `backend/chat_page_context.py` (uses)
- out: `backend/chat_semantic.py` (calls)
- out: `backend/chat_semantic.py` (imports)
- out: `backend/chat_telemetry.py` (calls)
- out: `backend/chat_telemetry.py` (imports)
- out: `backend/chat_workflow_queries.py` (calls)
- out: `backend/chat_workflow_queries.py` (imports)
- out: `backend/chat_workflows.py` (calls)
- out: `backend/chat_workflows.py` (imports)
- out: `backend/chat_workflows.py` (imports_from)
- out: `backend/dialogue_state.py` (calls)
- out: `backend/dialogue_state.py` (imports)

## Test leads (verify actual coverage)
- `backend/test_chat_agent.py`
