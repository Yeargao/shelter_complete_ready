# function-registry

Source SHA: `82ee748b48313d2254d5208a3fb51ffed6a53f2a`

Matched 105 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- FunctionSpec — `backend/chat_semantic.py:L16`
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
- IndexedTimeRole — `backend/chat_semantic.py:L153`
- literal_time() — `backend/chat_semantic.py:L169`
- local_comparison() — `backend/chat_semantic.py:L74`
- model_query_time() — `backend/chat_semantic.py:L269`
- model_selection() — `backend/chat_semantic.py:L120`
- QueryTimeSelection — `backend/chat_semantic.py:L158`
- Bounded semantic fallback for care observations, before generic date routing.… — `backend/chat_semantic.py:L1`
- High-precision two-assertion family; do not infer recovery from improvement. — `backend/chat_semantic.py:L75`
- safe_text() — `backend/chat_semantic.py:L110`
- SemanticSelection — `backend/chat_semantic.py:L45`
- time_candidates() — `backend/chat_semantic.py:L190`
- TimeRole — `backend/chat_semantic.py:L40`
- validate_query_time() — `backend/chat_semantic.py:L211`
- validate_selection() — `backend/chat_semantic.py:L55`
- care_task_steps() — `backend/chat_workflows.py:L30`
- guide() — `backend/chat_workflows.py:L86`
- health_flow() — `backend/chat_workflows.py:L118`
- own_tasks() — `backend/chat_workflows.py:L108`
- reply() — `backend/chat_workflows.py:L94`
- role_denied() — `backend/chat_workflows.py:L97`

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
- chat_semantic.py → IndexedTimeRole (contains; EXTRACTED)
- chat_semantic.py → literal_time() (contains; EXTRACTED)
- chat_semantic.py → local_comparison() (contains; EXTRACTED)
- chat_semantic.py → model_query_time() (contains; EXTRACTED)
- chat_semantic.py → model_selection() (contains; EXTRACTED)
- chat_semantic.py → QueryTimeSelection (contains; EXTRACTED)
- chat_semantic.py → safe_text() (contains; EXTRACTED)
- chat_semantic.py → SemanticSelection (contains; EXTRACTED)
- chat_semantic.py → time_candidates() (contains; EXTRACTED)
- chat_semantic.py → TimeRole (contains; EXTRACTED)
- chat_semantic.py → validate_query_time() (contains; EXTRACTED)
- chat_semantic.py → validate_selection() (contains; EXTRACTED)
- model_query_time() → time_candidates() (calls; EXTRACTED)
- model_query_time() → validate_query_time() (calls; EXTRACTED)
- model_selection() → safe_text() (calls; EXTRACTED)
- model_selection() → validate_selection() (calls; EXTRACTED)
- Bounded semantic fallback for care observations, before generic date routing.… → chat_semantic.py (rationale_for; EXTRACTED)
- High-precision two-assertion family; do not infer recovery from improvement. → local_comparison() (rationale_for; EXTRACTED)
- time_candidates() → literal_time() (calls; EXTRACTED)
- chat_workflows.py → care_task_steps() (contains; EXTRACTED)
- chat_workflows.py → guide() (contains; EXTRACTED)
- guide() → care_task_steps() (calls; EXTRACTED)
- guide() → health_flow() (contains; EXTRACTED)
- guide() → own_tasks() (contains; EXTRACTED)
