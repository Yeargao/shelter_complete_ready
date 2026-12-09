# backend/chat_incident.py

Source SHA: `ea19178acd6cccd81bc1c13c8dc9843b4c73fa03`

## Purpose
Chatbot routing, parsing, state or draft services.

## Modification constraints
Preserve authentication, role scope, CAS, confirmation, budgets and factual responses.

## Entry points and symbols
- chat_incident.py — `backend/chat_incident.py:L1`
- Understand observations without inferring a clinical result or creating a… — `backend/chat_incident.py:L1`
- categorize_with_model() — `backend/chat_incident.py:L102`
- Observation — `backend/chat_incident.py:L28`
- assess() — `backend/chat_incident.py:L47`
- Return an observation and internal resolution status, never a clinical result. — `backend/chat_incident.py:L48`
- classify() — `backend/chat_incident.py:L68`
- tasks() — `backend/chat_incident.py:L72`
- ModelCategory — `backend/chat_incident.py:L92`
- needs_model() — `backend/chat_incident.py:L97`
- Require an explicit observation request before spending a quota reservation. — `backend/chat_incident.py:L98`

## Cross-module dependency leads
- out: `backend/chat_semantic.py` (calls)
- out: `backend/chat_semantic.py` (imports)
- out: `backend/llm_service.py` (calls)
- out: `backend/llm_service.py` (imports)

## Supplemental Python import locations (source leads, not graph edges)
Showing 7 of 7 candidate locations. Verify runtime resolution.
- in: `backend/chat_agent.py` — import at `backend/chat_agent.py:L613`
- in: `backend/chat_agent.py` — import at `backend/chat_agent.py:L683`
- in: `backend/chat_agent.py` — import at `backend/chat_agent.py:L1395`
- out: `backend/care_workflow.py` — import at `backend/chat_incident.py:L73`
- out: `backend/chat_drafts.py` — import at `backend/chat_incident.py:L74`
- out: `backend/chat_semantic.py` — import at `backend/chat_incident.py:L103`
- out: `backend/llm_service.py` — import at `backend/chat_incident.py:L104`

## Test leads (verify actual coverage)
- No direct static match; consult browser-acceptance or relevant topic index.
