# workflow-graph

Source SHA: `708255be18e2472fea2a2ac585b4efb4a3c686ca`

Matched 439 nodes; showing 35 nodes and up to 40 adjacent edges.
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
- describe_next() — `backend/care_workflow.py:L252`
- display_label() — `backend/care_workflow.py:L207`
- next_task() — `backend/care_workflow.py:L229`
- outcomes() — `backend/care_workflow.py:L226`
- Care-task state machine. Keep historical treatment IDs, display 傷病治療. — `backend/care_workflow.py:L1`
- Validate only explicitly supplied dose dates, never infer a medical fact. — `backend/care_workflow.py:L216`
- Public directed graph derived from the report transition authority. — `backend/care_workflow.py:L286`
- report_date_rule() — `backend/care_workflow.py:L215`
- result_code() — `backend/care_workflow.py:L240`
- result_title() — `backend/care_workflow.py:L278`
- workflow_graph() — `backend/care_workflow.py:L285`
- edge() — `backend/care_workflow.py:L294`
- node() — `backend/care_workflow.py:L291`
- workflow_lines() — `backend/care_workflow.py:L260`
- answer() — `backend/chat_workflow_queries.py:L15`
- dispatch() — `backend/chat_workflow_queries.py:L169`
- Read-only, role-scoped queries over recorded task instances, not workflow… — `backend/chat_workflow_queries.py:L1`
- Server-owned trace name after actual authorized read; not a model proposal. — `backend/chat_workflow_queries.py:L170`
- assignment_conflicts() — `backend/task_instance_graph.py:L107`
- current_edges() — `backend/task_instance_graph.py:L10`
- matches() — `backend/task_instance_graph.py:L41`
- current_projection() — `backend/task_instance_graph.py:L130`
- edge() — `backend/task_instance_graph.py:L145`
- node() — `backend/task_instance_graph.py:L138`
- Evidence-backed traversal of the current stay's exact task incarnations. Carry… — `backend/task_instance_graph.py:L1`
- Timed resource-conflict edges, not care causation or cancellation edges. The… — `backend/task_instance_graph.py:L108`
- Internal evidence projection; callers must enforce their role scope.\n\n Report… — `backend/task_instance_graph.py:L11`

## Edges
- care_workflow.py → allowed() (contains; EXTRACTED)
- care_workflow.py → describe_next() (contains; EXTRACTED)
- care_workflow.py → display_label() (contains; EXTRACTED)
- care_workflow.py → next_task() (contains; EXTRACTED)
- care_workflow.py → outcomes() (contains; EXTRACTED)
- care_workflow.py → report_date_rule() (contains; EXTRACTED)
- care_workflow.py → result_code() (contains; EXTRACTED)
- care_workflow.py → result_title() (contains; EXTRACTED)
- care_workflow.py → workflow_graph() (contains; EXTRACTED)
- care_workflow.py → workflow_lines() (contains; EXTRACTED)
- describe_next() → display_label() (calls; EXTRACTED)
- describe_next() → next_task() (calls; EXTRACTED)
- Care-task state machine. Keep historical treatment IDs, display 傷病治療. → care_workflow.py (rationale_for; EXTRACTED)
- Validate only explicitly supplied dose dates, never infer a medical fact. → report_date_rule() (rationale_for; EXTRACTED)
- Public directed graph derived from the report transition authority. → workflow_graph() (rationale_for; EXTRACTED)
- result_code() → allowed() (calls; EXTRACTED)
- workflow_graph() → next_task() (calls; EXTRACTED)
- workflow_graph() → edge() (contains; EXTRACTED)
- workflow_graph() → node() (contains; EXTRACTED)
- edge() → node() (calls; EXTRACTED)
- node() → display_label() (calls; EXTRACTED)
- workflow_lines() → describe_next() (calls; EXTRACTED)
- workflow_lines() → display_label() (calls; EXTRACTED)
- chat_workflow_queries.py → care_workflow.py (imports; EXTRACTED)
- chat_workflow_queries.py → answer() (contains; EXTRACTED)
- chat_workflow_queries.py → dispatch() (contains; EXTRACTED)
- chat_workflow_queries.py → task_instance_graph.py (imports_from; EXTRACTED)
- chat_workflow_queries.py → current_edges() (imports; EXTRACTED)
- answer() → display_label() (calls; EXTRACTED)
- answer() → answer() (calls; EXTRACTED)
- answer() → current_edges() (calls; EXTRACTED)
- dispatch() → answer() (calls; EXTRACTED)
- Read-only, role-scoped queries over recorded task instances, not workflow… → chat_workflow_queries.py (rationale_for; EXTRACTED)
- Server-owned trace name after actual authorized read; not a model proposal. → dispatch() (rationale_for; EXTRACTED)
- task_instance_graph.py → assignment_conflicts() (contains; EXTRACTED)
- task_instance_graph.py → current_edges() (contains; EXTRACTED)
- task_instance_graph.py → current_projection() (contains; EXTRACTED)
- current_edges() → matches() (contains; EXTRACTED)
- current_projection() → assignment_conflicts() (calls; EXTRACTED)
- current_projection() → current_edges() (calls; EXTRACTED)
