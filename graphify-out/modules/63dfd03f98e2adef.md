# tests/test_assignment_connection_scope.py

Source SHA: `84bd58b44c166f9e1e5e9991baea285aa823778b`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_assignment_connection_scope.py — `tests/test_assignment_connection_scope.py:L1`
- Regression: all staff_assignments DB reads must occur inside an open connection. — `tests/test_assignment_connection_scope.py:L1`
- .setUpClass() — `tests/test_assignment_connection_scope.py:L11`
- .test_active_ids_query_runs_with_open_connection() — `tests/test_assignment_connection_scope.py:L17`
- .test_no_database_query_after_second_connection_scope() — `tests/test_assignment_connection_scope.py:L35`
- StaffAssignmentsConnectionScopeTests — `tests/test_assignment_connection_scope.py:L9`

## Cross-module dependency leads
- No static cross-module edge found; verify imports and callers.

## Test leads (verify actual coverage)
- `tests/test_assignment_connection_scope.py`
