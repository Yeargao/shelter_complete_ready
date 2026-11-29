# workflow-graph

Source SHA: `ada0488922e1fe36f397e9e51c71eba0a19a04e5`

Matched 139 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- care_workflow.py — `backend/care_workflow.py:L1`
- care_workflow_cases.py — `backend/care_workflow_cases.py:L1`
- chat_workflow_queries.py — `backend/chat_workflow_queries.py:L1`
- task_instance_graph.py — `backend/task_instance_graph.py:L1`
- weekly_schedule.py — `backend/weekly_schedule.py:L1`
- test_care_workflow_dialogue.py — `tests/test_care_workflow_dialogue.py:L1`
- test_weekly_schedule.py — `tests/test_weekly_schedule.py:L1`
- allowed() — `backend/care_workflow.py:L210`
- describe_next() — `backend/care_workflow.py:L241`
- display_label() — `backend/care_workflow.py:L207`
- next_task() — `backend/care_workflow.py:L218`
- outcomes() — `backend/care_workflow.py:L215`
- Care-task state machine. Keep historical treatment IDs, display 傷病治療. — `backend/care_workflow.py:L1`
- result_code() — `backend/care_workflow.py:L229`
- result_title() — `backend/care_workflow.py:L267`
- workflow_lines() — `backend/care_workflow.py:L249`
- answer() — `backend/chat_workflow_queries.py:L15`
- Read-only, role-scoped queries over recorded task instances, not workflow… — `backend/chat_workflow_queries.py:L1`
- Evidence-backed traversal of current-stay report dependencies. — `backend/task_instance_graph.py:L1`
- reachable() — `backend/task_instance_graph.py:L5`
- walk() — `backend/task_instance_graph.py:L24`
- mount() — `backend/weekly_schedule.py:L21`
- animal_photos() — `backend/weekly_schedule.py:L983`
- apply() — `backend/weekly_schedule.py:L813`
- as_task() — `backend/weekly_schedule.py:L233`
- audit_task() — `backend/weekly_schedule.py:L91`
- check_placement() — `backend/weekly_schedule.py:L897`
- clock() — `backend/weekly_schedule.py:L74`
- compare_animal_photos() — `backend/weekly_schedule.py:L999`
- create_task() — `backend/weekly_schedule.py:L935`
- daily_limit() — `backend/weekly_schedule.py:L255`
- eligible() — `backend/weekly_schedule.py:L277`
- ensure_weekly_schema() — `backend/weekly_schedule.py:L1351`
- event_state() — `backend/weekly_schedule.py:L97`
- fixed_task() — `backend/weekly_schedule.py:L273`

## Edges
- care_workflow.py → allowed() (contains; EXTRACTED)
- care_workflow.py → describe_next() (contains; EXTRACTED)
- care_workflow.py → display_label() (contains; EXTRACTED)
- care_workflow.py → next_task() (contains; EXTRACTED)
- care_workflow.py → outcomes() (contains; EXTRACTED)
- care_workflow.py → result_code() (contains; EXTRACTED)
- care_workflow.py → result_title() (contains; EXTRACTED)
- care_workflow.py → workflow_lines() (contains; EXTRACTED)
- describe_next() → display_label() (calls; EXTRACTED)
- describe_next() → next_task() (calls; EXTRACTED)
- Care-task state machine. Keep historical treatment IDs, display 傷病治療. → care_workflow.py (rationale_for; EXTRACTED)
- result_code() → allowed() (calls; EXTRACTED)
- workflow_lines() → describe_next() (calls; EXTRACTED)
- workflow_lines() → display_label() (calls; EXTRACTED)
- chat_workflow_queries.py → care_workflow.py (imports; EXTRACTED)
- chat_workflow_queries.py → answer() (contains; EXTRACTED)
- chat_workflow_queries.py → task_instance_graph.py (imports_from; EXTRACTED)
- chat_workflow_queries.py → reachable() (imports; EXTRACTED)
- answer() → display_label() (calls; EXTRACTED)
- answer() → answer() (calls; EXTRACTED)
- answer() → reachable() (calls; EXTRACTED)
- Read-only, role-scoped queries over recorded task instances, not workflow… → chat_workflow_queries.py (rationale_for; EXTRACTED)
- task_instance_graph.py → reachable() (contains; EXTRACTED)
- Evidence-backed traversal of current-stay report dependencies. → task_instance_graph.py (rationale_for; EXTRACTED)
- reachable() → walk() (contains; EXTRACTED)
- weekly_schedule.py → care_workflow.py (imports; EXTRACTED)
- weekly_schedule.py → mount() (contains; EXTRACTED)
- mount() → animal_photos() (contains; EXTRACTED)
- mount() → apply() (contains; EXTRACTED)
- mount() → as_task() (contains; EXTRACTED)
- mount() → audit_task() (contains; EXTRACTED)
- mount() → check_placement() (indirect_call; INFERRED)
- mount() → clock() (contains; EXTRACTED)
- mount() → compare_animal_photos() (contains; EXTRACTED)
- mount() → create_task() (contains; EXTRACTED)
- mount() → daily_limit() (indirect_call; INFERRED)
- mount() → eligible() (contains; EXTRACTED)
- mount() → ensure_weekly_schema() (indirect_call; INFERRED)
- mount() → event_state() (contains; EXTRACTED)
- mount() → fixed_task() (contains; EXTRACTED)
