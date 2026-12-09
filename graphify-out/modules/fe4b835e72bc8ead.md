# backend/chat_incident.py

Source SHA: `a479c2e34c244ffadaa9aa54f170ae78d3c591e0`

## Purpose
Chatbot routing, parsing, state or draft services.

## Modification constraints
Preserve authentication, role scope, CAS, confirmation, budgets and factual responses.

## Entry points and symbols
- chat_incident.py — `backend/chat_incident.py:L1`
- Understand observations without inferring a clinical result or creating a… — `backend/chat_incident.py:L1`
- Observation — `backend/chat_incident.py:L28`
- classify() — `backend/chat_incident.py:L36`
- tasks() — `backend/chat_incident.py:L48`
- ModelCategory — `backend/chat_incident.py:L68`
- needs_model() — `backend/chat_incident.py:L73`
- Require an explicit observation request before spending a quota reservation. — `backend/chat_incident.py:L74`
- categorize_with_model() — `backend/chat_incident.py:L78`

## Cross-module dependency leads
- out: `backend/chat_semantic.py` (calls)
- out: `backend/chat_semantic.py` (imports)
- out: `backend/llm_service.py` (calls)
- out: `backend/llm_service.py` (imports)

## Supplemental Python import locations (source leads, not graph edges)
Showing 5 of 5 candidate locations. Verify runtime resolution.
- in: `backend/chat_agent.py` — import at `backend/chat_agent.py:L673`
- out: `backend/care_workflow.py` — import at `backend/chat_incident.py:L49`
- out: `backend/chat_drafts.py` — import at `backend/chat_incident.py:L50`
- out: `backend/chat_semantic.py` — import at `backend/chat_incident.py:L79`
- out: `backend/llm_service.py` — import at `backend/chat_incident.py:L80`

## Test leads (verify actual coverage)
- No direct static match; consult browser-acceptance or relevant topic index.
