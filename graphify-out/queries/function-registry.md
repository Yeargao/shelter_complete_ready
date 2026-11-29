# function-registry

Source SHA: `e3d4ae3e4a8b1f958a0c3f6e15d3c703a2e90c17`

Matched 99 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- FunctionSpec — `backend/chat_semantic.py:L15`
- chat_queries.py — `backend/chat_queries.py:L1`
- chat_semantic.py — `backend/chat_semantic.py:L1`
- chat_workflows.py — `backend/chat_workflows.py:L1`
- smart_tools.py — `backend/smart_tools.py:L1`
- test_smart_tools.py — `backend/test_smart_tools.py:L1`
- test_chat_workflows.py — `tests/test_chat_workflows.py:L1`
- day_range() — `backend/chat_queries.py:L11`
- execute() — `backend/chat_queries.py:L49`
- hours() — `backend/chat_queries.py:L22`
- overlap() — `backend/chat_queries.py:L15`
- period_bounds() — `backend/chat_queries.py:L18`
- Execute validated chat query plans against the existing read-only schedule… — `backend/chat_queries.py:L1`
- All identifiers are resolved locally and rechecked by the caller; scope again… — `backend/chat_queries.py:L50`
- staff_metrics() — `backend/chat_queries.py:L25`
- local_comparison() — `backend/chat_semantic.py:L69`
- model_selection() — `backend/chat_semantic.py:L115`
- Bounded semantic fallback for care observations, before generic date routing.… — `backend/chat_semantic.py:L1`
- High-precision two-assertion family; do not infer recovery from improvement. — `backend/chat_semantic.py:L70`
- safe_text() — `backend/chat_semantic.py:L105`
- SemanticSelection — `backend/chat_semantic.py:L40`
- TimeRole — `backend/chat_semantic.py:L35`
- validate_selection() — `backend/chat_semantic.py:L50`
- care_task_steps() — `backend/chat_workflows.py:L30`
- guide() — `backend/chat_workflows.py:L86`
- health_flow() — `backend/chat_workflows.py:L118`
- own_tasks() — `backend/chat_workflows.py:L108`
- reply() — `backend/chat_workflows.py:L94`
- role_denied() — `backend/chat_workflows.py:L97`
- select_target() — `backend/chat_workflows.py:L99`
- task_line() — `backend/chat_workflows.py:L115`
- link() — `backend/chat_workflows.py:L19`
- prompt() — `backend/chat_workflows.py:L20`
- Role-aware, local-first product guidance and operational questions. No medical… — `backend/chat_workflows.py:L1`
- Explain the actual workbench, not the chatbot draft, using the shared… — `backend/chat_workflows.py:L31`

## Edges
- chat_queries.py → day_range() (contains; EXTRACTED)
- chat_queries.py → execute() (contains; EXTRACTED)
- chat_queries.py → hours() (contains; EXTRACTED)
- chat_queries.py → overlap() (contains; EXTRACTED)
- chat_queries.py → period_bounds() (contains; EXTRACTED)
- chat_queries.py → staff_metrics() (contains; EXTRACTED)
- execute() → day_range() (calls; EXTRACTED)
- execute() → hours() (calls; EXTRACTED)
- execute() → overlap() (calls; EXTRACTED)
- execute() → period_bounds() (calls; EXTRACTED)
- execute() → staff_metrics() (calls; EXTRACTED)
- Execute validated chat query plans against the existing read-only schedule… → chat_queries.py (rationale_for; EXTRACTED)
- All identifiers are resolved locally and rechecked by the caller; scope again… → execute() (rationale_for; EXTRACTED)
- staff_metrics() → overlap() (calls; EXTRACTED)
- staff_metrics() → period_bounds() (calls; EXTRACTED)
- chat_semantic.py → FunctionSpec (contains; EXTRACTED)
- chat_semantic.py → local_comparison() (contains; EXTRACTED)
- chat_semantic.py → model_selection() (contains; EXTRACTED)
- chat_semantic.py → safe_text() (contains; EXTRACTED)
- chat_semantic.py → SemanticSelection (contains; EXTRACTED)
- chat_semantic.py → TimeRole (contains; EXTRACTED)
- chat_semantic.py → validate_selection() (contains; EXTRACTED)
- model_selection() → safe_text() (calls; EXTRACTED)
- model_selection() → validate_selection() (calls; EXTRACTED)
- Bounded semantic fallback for care observations, before generic date routing.… → chat_semantic.py (rationale_for; EXTRACTED)
- High-precision two-assertion family; do not infer recovery from improvement. → local_comparison() (rationale_for; EXTRACTED)
- chat_workflows.py → care_task_steps() (contains; EXTRACTED)
- chat_workflows.py → guide() (contains; EXTRACTED)
- chat_workflows.py → link() (contains; EXTRACTED)
- chat_workflows.py → prompt() (contains; EXTRACTED)
- guide() → care_task_steps() (calls; EXTRACTED)
- guide() → health_flow() (contains; EXTRACTED)
- guide() → own_tasks() (contains; EXTRACTED)
- guide() → reply() (contains; EXTRACTED)
- guide() → role_denied() (contains; EXTRACTED)
- guide() → select_target() (contains; EXTRACTED)
- guide() → task_line() (contains; EXTRACTED)
- guide() → link() (calls; EXTRACTED)
- guide() → prompt() (calls; EXTRACTED)
- health_flow() → own_tasks() (calls; EXTRACTED)
