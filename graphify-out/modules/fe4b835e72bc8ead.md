# backend/chat_incident.py

Source SHA: `7c97c3935463be9f9f3a4d1f0cdf7595a6864bed`

## Purpose
Chatbot routing, parsing, state or draft services.

## Modification constraints
Preserve authentication, role scope, CAS, confirmation, budgets and factual responses.

## Entry points and symbols
- chat_incident.py — `backend/chat_incident.py:L1`
- Understand observations without inferring a clinical result or creating a… — `backend/chat_incident.py:L1`
- needs_model() — `backend/chat_incident.py:L104`
- Require an explicit observation request before spending a quota reservation. — `backend/chat_incident.py:L105`
- categorize_with_model() — `backend/chat_incident.py:L109`
- Observation — `backend/chat_incident.py:L28`
- assess() — `backend/chat_incident.py:L50`
- Return an observation and internal resolution status, never a clinical result. — `backend/chat_incident.py:L51`
- classify() — `backend/chat_incident.py:L75`
- tasks() — `backend/chat_incident.py:L79`
- ModelCategory — `backend/chat_incident.py:L99`

## Cross-module dependency leads
- out: `backend/chat_semantic.py` (calls)
- out: `backend/chat_semantic.py` (imports)
- out: `backend/llm_service.py` (calls)
- out: `backend/llm_service.py` (imports)

## Supplemental Python import locations (source leads, not graph edges)
Showing 7 of 7 candidate locations. Verify runtime resolution.
- in: `backend/chat_agent.py` — import at `backend/chat_agent.py:L613`
- in: `backend/chat_agent.py` — import at `backend/chat_agent.py:L683`
- in: `backend/chat_agent.py` — import at `backend/chat_agent.py:L1396`
- out: `backend/care_workflow.py` — import at `backend/chat_incident.py:L80`
- out: `backend/chat_drafts.py` — import at `backend/chat_incident.py:L81`
- out: `backend/chat_semantic.py` — import at `backend/chat_incident.py:L110`
- out: `backend/llm_service.py` — import at `backend/chat_incident.py:L111`

## Test leads (verify actual coverage)
- No direct static match; consult browser-acceptance or relevant topic index.
