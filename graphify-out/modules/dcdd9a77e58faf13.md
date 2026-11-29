# backend/chat_agent.py

Source SHA: `b2027ded35708e7b1c8b5ed1c6b49ebe85b2e7e4`

## Purpose
Authenticated agent orchestration, drafts, state transitions and confirmation endpoints.

## Modification constraints
Preserve CAS, role validation, draft ownership and atomic writes; do not execute model suggestions.

## Entry points and symbols
- chat_agent.py — `backend/chat_agent.py:L1`
- Local-first agent: explicit drafts, role-scoped reads and transactional… — `backend/chat_agent.py:L1`
- action() — `backend/chat_agent.py:L1083`
- report_draft() — `backend/chat_agent.py:L1108`
- migrate() — `backend/chat_agent.py:L111`
- cancel_reports() — `backend/chat_agent.py:L1142`
- evaluation() — `backend/chat_agent.py:L1156`
- statuses() — `backend/chat_agent.py:L1161`
- _migrate() — `backend/chat_agent.py:L122`
- snapshot() — `backend/chat_agent.py:L143`
- resolve() — `backend/chat_agent.py:L152`
- describe_edit() — `backend/chat_agent.py:L173`
- draft() — `backend/chat_agent.py:L182`
- restore_medical() — `backend/chat_agent.py:L211`
- apply_action() — `backend/chat_agent.py:L230`
- AgentInput — `backend/chat_agent.py:L277`
- ActionInput — `backend/chat_agent.py:L282`
- read_only_connection() — `backend/chat_agent.py:L287`
- mount() — `backend/chat_agent.py:L297`
- turn() — `backend/chat_agent.py:L302`
- message() — `backend/chat_agent.py:L307`
- chat() — `backend/chat_agent.py:L310`
- handled() — `backend/chat_agent.py:L313`
- today() — `backend/chat_agent.py:L38`
- stamp() — `backend/chat_agent.py:L40`
- dump() — `backend/chat_agent.py:L42`
- normalize_date() — `backend/chat_agent.py:L45`
- parse_edit() — `backend/chat_agent.py:L67`
- Only explicit assertions become drafts, never questions or invented dates. — `backend/chat_agent.py:L68`
- put() — `backend/chat_agent.py:L75`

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
