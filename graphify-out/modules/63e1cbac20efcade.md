# backend/chat_workflows.py

Source SHA: `6249b0c2aa4bc89e8dd78e5bdcfebbf1443d5fe5`

## Purpose
Chatbot routing, parsing, state or draft services.

## Modification constraints
Preserve authentication, role scope, CAS, confirmation, budgets and factual responses.

## Entry points and symbols
- chat_workflows.py — `backend/chat_workflows.py:L1`
- Role-aware, local-first product guidance and operational questions. No medical… — `backend/chat_workflows.py:L1`
- role_denied() — `backend/chat_workflows.py:L102`
- select_target() — `backend/chat_workflows.py:L104`
- own_tasks() — `backend/chat_workflows.py:L113`
- task_line() — `backend/chat_workflows.py:L120`
- health_flow() — `backend/chat_workflows.py:L123`
- link() — `backend/chat_workflows.py:L19`
- prompt() — `backend/chat_workflows.py:L20`
- care_task_steps() — `backend/chat_workflows.py:L35`
- Explain the actual workbench, not the chatbot draft, using the shared… — `backend/chat_workflows.py:L36`
- reverse_topic() — `backend/chat_workflows.py:L75`
- Keep inverse operations separate from affirmative care outcomes and draft notes. — `backend/chat_workflows.py:L76`
- guide() — `backend/chat_workflows.py:L91`
- Return (turn, active animal) or None. All staff reads are explicitly scoped. — `backend/chat_workflows.py:L92`
- reply() — `backend/chat_workflows.py:L99`

## Cross-module dependency leads
- in: `backend/chat_agent.py` (calls)
- in: `backend/chat_agent.py` (imports)
- in: `backend/chat_agent.py` (imports_from)
- in: `backend/chat_extensions.py` (calls)
- in: `backend/chat_extensions.py` (imports)
- out: `backend/care_workflow.py` (calls)
- out: `backend/care_workflow.py` (imports)
- out: `backend/chat_intent.py` (calls)
- out: `backend/chat_intent.py` (imports)
- out: `backend/main.py` (indirect_call)
- out: `backend/report_reversal.py` (imports)

## Supplemental Python import locations (source leads, not graph edges)
Showing 9 of 9 candidate locations. Verify runtime resolution.
- in: `backend/chat_agent.py` — import at `backend/chat_agent.py:L23`
- in: `backend/chat_extensions.py` — import at `backend/chat_extensions.py:L12`
- in: `tests/test_care_workflow_dialogue.py` — import at `tests/test_care_workflow_dialogue.py:L197`
- in: `tests/test_chat_report_drafts.py` — import at `tests/test_chat_report_drafts.py:L181`
- in: `tests/test_chat_report_drafts.py` — import at `tests/test_chat_report_drafts.py:L397`
- in: `tests/test_chat_workflows.py` — import at `tests/test_chat_workflows.py:L126`
- out: `backend/care_workflow.py` — import at `backend/chat_workflows.py:L9`
- out: `backend/chat_intent.py` — import at `backend/chat_workflows.py:L8`
- out: `backend/report_reversal.py` — import at `backend/chat_workflows.py:L10`

## Test leads (verify actual coverage)
- `tests/test_chat_workflows.py`
