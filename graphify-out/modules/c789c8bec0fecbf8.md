# scripts/measure_resource_solver.py

Source SHA: `0a42f1229c32492ab167f62797dad52682498158`

## Purpose
Development and research tooling.

## Modification constraints
Use bounded output, verify source versions and avoid secrets.

## Entry points and symbols
- measure_resource_solver.py — `scripts/measure_resource_solver.py:L1`
- Disposable 512 MiB/0.1 CPU solver measurement; not production sizing. Identical… — `scripts/measure_resource_solver.py:L1`
- sample() — `scripts/measure_resource_solver.py:L104`
- read_int() — `scripts/measure_resource_solver.py:L23`
- rss() — `scripts/measure_resource_solver.py:L25`
- events() — `scripts/measure_resource_solver.py:L27`
- fixture() — `scripts/measure_resource_solver.py:L29`
- verify() — `scripts/measure_resource_solver.py:L36`
- pilot() — `scripts/measure_resource_solver.py:L66`
- main() — `scripts/measure_resource_solver.py:L84`

## Cross-module dependency leads
- out: `backend/low_memory_runtime.py` (imports)
- out: `backend/resource_solver_transport.py` (calls)
- out: `backend/resource_solver_transport.py` (imports_from)

## Supplemental Python import locations (source leads, not graph edges)
Showing 4 of 4 candidate locations. Verify runtime resolution.
- in: `tests/test_resource_worker_queue.py` — import at `tests/test_resource_worker_queue.py:L71`
- out: `backend/low_memory_runtime.py` — import at `scripts/measure_resource_solver.py:L19`
- out: `backend/resource_solver_core.py` — import at `scripts/measure_resource_solver.py:L115`
- out: `backend/resource_solver_transport.py` — import at `scripts/measure_resource_solver.py:L20`

## Test leads (verify actual coverage)
- No direct static match; consult browser-acceptance or relevant topic index.
