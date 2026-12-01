# backend/chat_workflows.py

Source SHA: `e5fd144e17dc9e3f03de6a2c1da4ec60c30df035`

## Purpose
Chatbot routing, parsing, state or draft services.

## Modification constraints
Preserve authentication, role scope, CAS, confirmation, budgets and factual responses.

## Entry points and symbols
- chat_workflows.py — `backend/chat_workflows.py:L1`
- Role-aware, local-first product guidance and operational questions. No medical… — `backend/chat_workflows.py:L1`
- own_tasks() — `backend/chat_workflows.py:L107`
- task_line() — `backend/chat_workflows.py:L114`
- health_flow() — `backend/chat_workflows.py:L117`
- link() — `backend/chat_workflows.py:L18`
- prompt() — `backend/chat_workflows.py:L19`
- care_task_steps() — `backend/chat_workflows.py:L29`
- Explain the actual workbench, not the chatbot draft, using the shared… — `backend/chat_workflows.py:L30`
- reverse_topic() — `backend/chat_workflows.py:L69`
- Keep inverse operations separate from affirmative care outcomes and draft notes. — `backend/chat_workflows.py:L70`
- guide() — `backend/chat_workflows.py:L85`
- Return (turn, active animal) or None. All staff reads are explicitly scoped. — `backend/chat_workflows.py:L86`
- reply() — `backend/chat_workflows.py:L93`
- role_denied() — `backend/chat_workflows.py:L96`
- select_target() — `backend/chat_workflows.py:L98`

## Cross-module dependency leads
- in: `backend/chat_agent.py` (calls)
- in: `backend/chat_agent.py` (imports)
- in: `backend/chat_agent.py` (imports_from)
- out: `backend/care_workflow.py` (calls)
- out: `backend/care_workflow.py` (imports)
- out: `backend/chat_intent.py` (calls)
- out: `backend/chat_intent.py` (imports)
- out: `backend/main.py` (indirect_call)

## Test leads (verify actual coverage)
- `tests/test_chat_workflows.py`
