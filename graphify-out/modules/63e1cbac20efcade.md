# backend/chat_workflows.py

Source SHA: `ef44d37640bad38e0ba62832027b785f8073b4e5`

## Purpose
Chatbot routing, parsing, state or draft services.

## Modification constraints
Preserve authentication, role scope, CAS, confirmation, budgets and factual responses.

## Entry points and symbols
- chat_workflows.py — `backend/chat_workflows.py:L1`
- Role-aware, local-first product guidance and operational questions. No medical… — `backend/chat_workflows.py:L1`
- own_tasks() — `backend/chat_workflows.py:L108`
- task_line() — `backend/chat_workflows.py:L115`
- health_flow() — `backend/chat_workflows.py:L118`
- link() — `backend/chat_workflows.py:L19`
- prompt() — `backend/chat_workflows.py:L20`
- care_task_steps() — `backend/chat_workflows.py:L30`
- Explain the actual workbench, not the chatbot draft, using the shared… — `backend/chat_workflows.py:L31`
- reverse_topic() — `backend/chat_workflows.py:L70`
- Keep inverse operations separate from affirmative care outcomes and draft notes. — `backend/chat_workflows.py:L71`
- guide() — `backend/chat_workflows.py:L86`
- Return (turn, active animal) or None. All staff reads are explicitly scoped. — `backend/chat_workflows.py:L87`
- reply() — `backend/chat_workflows.py:L94`
- role_denied() — `backend/chat_workflows.py:L97`
- select_target() — `backend/chat_workflows.py:L99`

## Cross-module dependency leads
- in: `backend/chat_agent.py` (calls)
- in: `backend/chat_agent.py` (imports)
- in: `backend/chat_agent.py` (imports_from)
- out: `backend/care_workflow.py` (calls)
- out: `backend/care_workflow.py` (imports)
- out: `backend/chat_intent.py` (calls)
- out: `backend/chat_intent.py` (imports)
- out: `backend/main.py` (indirect_call)
- out: `backend/report_reversal.py` (calls)
- out: `backend/report_reversal.py` (imports)

## Test leads (verify actual coverage)
- `tests/test_chat_workflows.py`
