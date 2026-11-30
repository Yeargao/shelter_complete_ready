# workflow-graph

Source SHA: `01e719378ccced88cbf655459cc4438c9cc28208`

Matched 165 nodes; showing 35 nodes and up to 40 adjacent edges.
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
- dispatch() — `backend/chat_workflow_queries.py:L169`
- Read-only, role-scoped queries over recorded task instances, not workflow… — `backend/chat_workflow_queries.py:L1`
- Server-owned trace name after actual authorized read; not a model proposal. — `backend/chat_workflow_queries.py:L170`
- current_edges() — `backend/task_instance_graph.py:L9`
- Evidence-backed traversal of the current stay's exact task incarnations. Carry… — `backend/task_instance_graph.py:L1`
- reachable() — `backend/task_instance_graph.py:L33`
- walk() — `backend/task_instance_graph.py:L40`
- mount() — `backend/weekly_schedule.py:L22`
- animal_photos() — `backend/weekly_schedule.py:L985`
- apply() — `backend/weekly_schedule.py:L815`
- as_task() — `backend/weekly_schedule.py:L235`
- audit_task() — `backend/weekly_schedule.py:L92`
- check_placement() — `backend/weekly_schedule.py:L899`
- clock() — `backend/weekly_schedule.py:L75`
- compare_animal_photos() — `backend/weekly_schedule.py:L1001`
- create_task() — `backend/weekly_schedule.py:L937`
- daily_limit() — `backend/weekly_schedule.py:L257`
- eligible() — `backend/weekly_schedule.py:L279`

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
- chat_workflow_queries.py → dispatch() (contains; EXTRACTED)
- chat_workflow_queries.py → task_instance_graph.py (imports_from; EXTRACTED)
- chat_workflow_queries.py → current_edges() (imports; EXTRACTED)
- chat_workflow_queries.py → reachable() (imports; EXTRACTED)
- answer() → display_label() (calls; EXTRACTED)
- answer() → answer() (calls; EXTRACTED)
- answer() → current_edges() (calls; EXTRACTED)
- answer() → reachable() (calls; EXTRACTED)
- dispatch() → answer() (calls; EXTRACTED)
- Read-only, role-scoped queries over recorded task instances, not workflow… → chat_workflow_queries.py (rationale_for; EXTRACTED)
- Server-owned trace name after actual authorized read; not a model proposal. → dispatch() (rationale_for; EXTRACTED)
- task_instance_graph.py → current_edges() (contains; EXTRACTED)
- task_instance_graph.py → reachable() (contains; EXTRACTED)
- Evidence-backed traversal of the current stay's exact task incarnations. Carry… → task_instance_graph.py (rationale_for; EXTRACTED)
- reachable() → current_edges() (calls; EXTRACTED)
- reachable() → walk() (contains; EXTRACTED)
- weekly_schedule.py → care_workflow.py (imports; EXTRACTED)
- weekly_schedule.py → mount() (contains; EXTRACTED)
- mount() → animal_photos() (contains; EXTRACTED)
- mount() → apply() (contains; EXTRACTED)
- mount() → as_task() (contains; EXTRACTED)
- mount() → audit_task() (contains; EXTRACTED)
- mount() → check_placement() (indirect_call; INFERRED)
- mount() → clock() (contains; EXTRACTED)
