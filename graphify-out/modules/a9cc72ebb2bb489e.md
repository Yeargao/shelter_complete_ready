# backend/chat_workflow_queries.py

Source SHA: `461f3a78e043833a647ab4a01b344e228a0e5ab0`

## Purpose
Chatbot routing, parsing, state or draft services.

## Modification constraints
Preserve authentication, role scope, CAS, confirmation, budgets and factual responses.

## Entry points and symbols
- chat_workflow_queries.py — `backend/chat_workflow_queries.py:L1`
- Read-only, role-scoped queries over recorded task instances, not workflow… — `backend/chat_workflow_queries.py:L1`
- answer() — `backend/chat_workflow_queries.py:L15`
- dispatch() — `backend/chat_workflow_queries.py:L169`
- Server-owned trace name after actual authorized read; not a model proposal. — `backend/chat_workflow_queries.py:L170`

## Cross-module dependency leads
- in: `backend/chat_agent.py` (calls)
- in: `backend/chat_agent.py` (imports)
- out: `backend/care_workflow.py` (calls)
- out: `backend/care_workflow.py` (imports)
- out: `backend/chat_page_context.py` (calls)
- out: `backend/chat_page_context.py` (imports)
- out: `backend/chat_page_context.py` (imports_from)
- out: `backend/report_reversal.py` (imports)
- out: `backend/task_instance_graph.py` (calls)
- out: `backend/task_instance_graph.py` (imports)
- out: `backend/task_instance_graph.py` (imports_from)

## Test leads (verify actual coverage)
- No direct static match; consult browser-acceptance or relevant topic index.
