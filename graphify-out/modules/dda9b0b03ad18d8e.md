# backend/resource_revision.py

Source SHA: `fbd0e76ff21969ed52c72be3e7d574286c5931bb`

## Purpose
Backend source; inspect actual entry points before editing.

## Modification constraints
Verify permissions, database effects, compatibility and existing tests.

## Entry points and symbols
- resource_revision.py — `backend/resource_revision.py:L1`
- Stream the exact legacy json.dumps(list_of_dicts) bytes into the CAS digest. — `backend/resource_revision.py:L1`
- update_rows_digest() — `backend/resource_revision.py:L5`

## Cross-module dependency leads
- in: `backend/weekly_schedule.py` (calls)
- in: `backend/weekly_schedule.py` (imports)
- in: `tests/test_resource_revision.py` (calls)
- in: `tests/test_resource_revision.py` (imports_from)

## Supplemental Python import locations (source leads, not graph edges)
Showing 2 of 2 candidate locations. Verify runtime resolution.
- in: `backend/weekly_schedule.py` — import at `backend/weekly_schedule.py:L451`
- in: `tests/test_resource_revision.py` — import at `tests/test_resource_revision.py:L8`

## Test leads (verify actual coverage)
- `tests/test_resource_revision.py`
