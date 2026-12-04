# backend/chat_agent.py

Source SHA: `b2da09c1f56e6784b72d9ee0555935d794f1bf04`

## Purpose
Authenticated agent orchestration, drafts, state transitions and confirmation endpoints.

## Modification constraints
Preserve CAS, role validation, draft ownership and atomic writes; do not execute model suggestions.

## Entry points and symbols
- chat_agent.py — `backend/chat_agent.py:L1`
- Local-first agent: explicit drafts, role-scoped reads and transactional… — `backend/chat_agent.py:L1`
- migrate() — `backend/chat_agent.py:L125`
- _migrate() — `backend/chat_agent.py:L136`
- snapshot() — `backend/chat_agent.py:L157`
- cancel_schedule_previews() — `backend/chat_agent.py:L1573`
- preview_admin_action() — `backend/chat_agent.py:L1581`
- action() — `backend/chat_agent.py:L1605`
- report_draft() — `backend/chat_agent.py:L1636`
- resolve() — `backend/chat_agent.py:L166`
- cancel_reports() — `backend/chat_agent.py:L1670`
- evaluation() — `backend/chat_agent.py:L1684`
- statuses() — `backend/chat_agent.py:L1689`
- describe_edit() — `backend/chat_agent.py:L187`
- draft() — `backend/chat_agent.py:L196`
- restore_medical() — `backend/chat_agent.py:L225`
- apply_action() — `backend/chat_agent.py:L244`
- AgentInput — `backend/chat_agent.py:L295`
- ActionInput — `backend/chat_agent.py:L300`
- AdminActionInput — `backend/chat_agent.py:L304`
- AdminPreviewInput — `backend/chat_agent.py:L307`
- admin_action_session() — `backend/chat_agent.py:L310`
- admin_action_preview_state() — `backend/chat_agent.py:L316`
- admin_action_projection() — `backend/chat_agent.py:L327`
- read_only_connection() — `backend/chat_agent.py:L334`
- mount() — `backend/chat_agent.py:L344`
- turn() — `backend/chat_agent.py:L349`
- message() — `backend/chat_agent.py:L354`
- checked_session_version() — `backend/chat_agent.py:L356`
- run_typed_read_plan() — `backend/chat_agent.py:L370`
- session_version() — `backend/chat_agent.py:L382`
- explicit_report_task_ids() — `backend/chat_agent.py:L40`
- Recognize actual generated ID families, not arbitrary text or dates. Keep IDs… — `backend/chat_agent.py:L41`
- care_guide() — `backend/chat_agent.py:L499`
- chat() — `backend/chat_agent.py:L508`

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
- out: `backend/chat_workflows.py` (imports)
- out: `backend/chat_workflows.py` (imports_from)

## Supplemental Python import locations (source leads, not graph edges)
Showing 32 of 37 candidate locations. Verify runtime resolution.
- in: `backend/agent_evaluation.py` — import at `backend/agent_evaluation.py:L10`
- in: `backend/test_chat_agent.py` — import at `backend/test_chat_agent.py:L6`
- in: `backend/weekly_schedule.py` — import at `backend/weekly_schedule.py:L2358`
- in: `tests/test_chat_report_drafts.py` — import at `tests/test_chat_report_drafts.py:L353`
- in: `tests/test_chat_report_drafts.py` — import at `tests/test_chat_report_drafts.py:L499`
- in: `tests/test_chat_report_drafts.py` — import at `tests/test_chat_report_drafts.py:L887`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L3997`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4035`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4089`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4157`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4225`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4303`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4338`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4384`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4430`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4480`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4533`
- in: `tests/test_weekly_schedule.py` — import at `tests/test_weekly_schedule.py:L4573`
- out: `backend/agent_evaluation.py` — import at `backend/chat_agent.py:L1686`
- out: `backend/care_dialogue.py` — import at `backend/chat_agent.py:L19`
- out: `backend/care_workflow.py` — import at `backend/chat_agent.py:L18`
- out: `backend/chat_amendment.py` — import at `backend/chat_agent.py:L671`
- out: `backend/chat_amendment.py` — import at `backend/chat_agent.py:L684`
- out: `backend/chat_drafts.py` — import at `backend/chat_agent.py:L21`
- out: `backend/chat_extensions.py` — import at `backend/chat_agent.py:L15`
- out: `backend/chat_intent.py` — import at `backend/chat_agent.py:L13`
- out: `backend/chat_page_context.py` — import at `backend/chat_agent.py:L10`
- out: `backend/chat_semantic.py` — import at `backend/chat_agent.py:L20`
- out: `backend/chat_telemetry.py` — import at `backend/chat_agent.py:L14`
- out: `backend/chat_workflow_queries.py` — import at `backend/chat_agent.py:L17`
- out: `backend/chat_workflows.py` — import at `backend/chat_agent.py:L22`
- out: `backend/dialogue_state.py` — import at `backend/chat_agent.py:L16`

## Test leads (verify actual coverage)
- `backend/test_chat_agent.py`
- `tests/test_chat_report_drafts.py`
- `tests/test_document_governance.py`
