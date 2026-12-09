# backend/chat_agent.py

Source SHA: `51b6fd6dc8751452ac71002c8f9e15fbe9c362be`

## Purpose
Authenticated agent orchestration, drafts, state transitions and confirmation endpoints.

## Modification constraints
Preserve CAS, role validation, draft ownership and atomic writes; do not execute model suggestions.

## Entry points and symbols
- chat_agent.py — `backend/chat_agent.py:L1`
- Local-first agent: explicit drafts, role-scoped reads and transactional… — `backend/chat_agent.py:L1`
- migrate() — `backend/chat_agent.py:L126`
- _migrate() — `backend/chat_agent.py:L137`
- snapshot() — `backend/chat_agent.py:L158`
- resolve() — `backend/chat_agent.py:L167`
- cancel_schedule_previews() — `backend/chat_agent.py:L1694`
- preview_admin_action() — `backend/chat_agent.py:L1702`
- action() — `backend/chat_agent.py:L1726`
- report_draft() — `backend/chat_agent.py:L1757`
- cancel_reports() — `backend/chat_agent.py:L1791`
- evaluation() — `backend/chat_agent.py:L1805`
- statuses() — `backend/chat_agent.py:L1810`
- describe_edit() — `backend/chat_agent.py:L188`
- draft() — `backend/chat_agent.py:L197`
- restore_medical() — `backend/chat_agent.py:L226`
- apply_action() — `backend/chat_agent.py:L245`
- AgentInput — `backend/chat_agent.py:L296`
- ActionInput — `backend/chat_agent.py:L301`
- AdminActionInput — `backend/chat_agent.py:L305`
- AdminPreviewInput — `backend/chat_agent.py:L308`
- admin_action_session() — `backend/chat_agent.py:L311`
- admin_action_preview_state() — `backend/chat_agent.py:L317`
- admin_action_projection() — `backend/chat_agent.py:L328`
- read_only_connection() — `backend/chat_agent.py:L335`
- mount() — `backend/chat_agent.py:L345`
- turn() — `backend/chat_agent.py:L350`
- message() — `backend/chat_agent.py:L355`
- checked_session_version() — `backend/chat_agent.py:L357`
- run_typed_read_plan() — `backend/chat_agent.py:L371`
- session_version() — `backend/chat_agent.py:L383`
- explicit_report_task_ids() — `backend/chat_agent.py:L41`
- Recognize actual generated ID families, not arbitrary text or dates. Keep IDs… — `backend/chat_agent.py:L42`
- care_guide() — `backend/chat_agent.py:L500`
- chat() — `backend/chat_agent.py:L509`

## Cross-module dependency leads
- in: `backend/agent_evaluation.py` (calls)
- in: `backend/agent_evaluation.py` (imports)
- in: `backend/test_chat_agent.py` (calls)
- in: `backend/test_chat_agent.py` (imports)
- in: `backend/weekly_schedule.py` (calls)
- in: `backend/weekly_schedule.py` (imports)
- in: `tests/test_chat_report_drafts.py` (calls)
- out: `backend/agent_evaluation.py` (calls)
- out: `backend/agent_evaluation.py` (imports)
- out: `backend/care_dialogue.py` (calls)
- out: `backend/care_dialogue.py` (imports)
- out: `backend/care_workflow.py` (calls)
- out: `backend/care_workflow.py` (imports)
- out: `backend/chat_amendment_semantic.py` (calls)
- out: `backend/chat_amendment_semantic.py` (imports)
- out: `backend/chat_drafts.py` (calls)
- out: `backend/chat_drafts.py` (imports)
- out: `backend/chat_extensions.py` (calls)
- out: `backend/chat_extensions.py` (imports)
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

## Supplemental Python import locations (source leads, not graph edges)
Showing 32 of 42 candidate locations. Verify runtime resolution.
- in: `backend/agent_evaluation.py` — import at `backend/agent_evaluation.py:L10`
- in: `backend/test_chat_agent.py` — import at `backend/test_chat_agent.py:L6`
- in: `backend/weekly_schedule.py` — import at `backend/weekly_schedule.py:L2185`
- in: `tests/test_chat_report_drafts.py` — import at `tests/test_chat_report_drafts.py:L515`
- in: `tests/test_chat_report_drafts.py` — import at `tests/test_chat_report_drafts.py:L661`
- in: `tests/test_chat_report_drafts.py` — import at `tests/test_chat_report_drafts.py:L1049`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L3292`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4265`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4303`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4357`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4425`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4493`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4571`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4606`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4652`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4698`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4748`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4801`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4841`
- out: `backend/agent_evaluation.py` — import at `backend/chat_agent.py:L1807`
- out: `backend/care_dialogue.py` — import at `backend/chat_agent.py:L20`
- out: `backend/care_workflow.py` — import at `backend/chat_agent.py:L19`
- out: `backend/chat_amendment.py` — import at `backend/chat_agent.py:L788`
- out: `backend/chat_amendment_semantic.py` — import at `backend/chat_agent.py:L776`
- out: `backend/chat_drafts.py` — import at `backend/chat_agent.py:L22`
- out: `backend/chat_extensions.py` — import at `backend/chat_agent.py:L15`
- out: `backend/chat_incident.py` — import at `backend/chat_agent.py:L613`
- out: `backend/chat_incident.py` — import at `backend/chat_agent.py:L683`
- out: `backend/chat_incident.py` — import at `backend/chat_agent.py:L1383`
- out: `backend/chat_intent.py` — import at `backend/chat_agent.py:L13`
- out: `backend/chat_page_context.py` — import at `backend/chat_agent.py:L10`
- out: `backend/chat_semantic.py` — import at `backend/chat_agent.py:L21`

## Test leads (verify actual coverage)
- `backend/test_chat_agent.py`
- `tests/test_chat_report_drafts.py`
- `tests/test_document_governance.py`
