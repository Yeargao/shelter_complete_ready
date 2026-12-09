# backend/chat_incident.py

Source SHA: `708255be18e2472fea2a2ac585b4efb4a3c686ca`

## Purpose
Chatbot routing, parsing, state or draft services.

## Modification constraints
Preserve authentication, role scope, CAS, confirmation, budgets and factual responses.

## Entry points and symbols
- chat_incident.py — `backend/chat_incident.py:L1`
- Understand observations without inferring a clinical result or creating a… — `backend/chat_incident.py:L1`
- Observation — `backend/chat_incident.py:L28`
- classify() — `backend/chat_incident.py:L37`
- tasks() — `backend/chat_incident.py:L49`
- ModelCategory — `backend/chat_incident.py:L69`
- needs_model() — `backend/chat_incident.py:L74`
- Require an explicit observation request before spending a quota reservation. — `backend/chat_incident.py:L75`
- categorize_with_model() — `backend/chat_incident.py:L79`

## Cross-module dependency leads
- out: `backend/chat_semantic.py` (calls)
- out: `backend/chat_semantic.py` (imports)
- out: `backend/llm_service.py` (calls)
- out: `backend/llm_service.py` (imports)

## Supplemental Python import locations (source leads, not graph edges)
Showing 6 of 6 candidate locations. Verify runtime resolution.
- in: `backend/chat_agent.py` — import at `backend/chat_agent.py:L673`
- in: `backend/chat_agent.py` — import at `backend/chat_agent.py:L1352`
- out: `backend/care_workflow.py` — import at `backend/chat_incident.py:L50`
- out: `backend/chat_drafts.py` — import at `backend/chat_incident.py:L51`
- out: `backend/chat_semantic.py` — import at `backend/chat_incident.py:L80`
- out: `backend/llm_service.py` — import at `backend/chat_incident.py:L81`

## Test leads (verify actual coverage)
- No direct static match; consult browser-acceptance or relevant topic index.
