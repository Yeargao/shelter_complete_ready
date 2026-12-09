# backend/adoption_paging.py

Source SHA: `6249b0c2aa4bc89e8dd78e5bdcfebbf1443d5fe5`

## Purpose
Backend source; inspect actual entry points before editing.

## Modification constraints
Verify permissions, database effects, compatibility and existing tests.

## Entry points and symbols
- adoption_paging.py — `backend/adoption_paging.py:L1`
- Bounded presentation of an already ranked adoption catalog. No model,… — `backend/adoption_paging.py:L1`
- BrowsePage — `backend/adoption_paging.py:L14`
- present_ranked() — `backend/adoption_paging.py:L21`
- Keep the legacy contract when page is omitted; filter after global ranking.… — `backend/adoption_paging.py:L22`
- DisplayFilters — `backend/adoption_paging.py:L7`

## Cross-module dependency leads
- in: `backend/adoption_routes.py` (calls)
- in: `backend/adoption_routes.py` (imports)
- in: `backend/adoption_routes.py` (imports_from)
- in: `backend/adoption_routes.py` (uses)
- in: `backend/adoption_snapshot.py` (calls)
- in: `backend/adoption_snapshot.py` (imports)
- in: `backend/adoption_snapshot.py` (imports_from)
- in: `tests/test_adoption_paging.py` (calls)
- in: `tests/test_adoption_paging.py` (imports_from)
- in: `tests/test_adoption_paging.py` (uses)
- in: `tests/test_adoption_snapshot.py` (calls)
- in: `tests/test_adoption_snapshot.py` (imports_from)
- in: `tests/test_adoption_snapshot.py` (uses)

## Supplemental Python import locations (source leads, not graph edges)
Showing 4 of 4 candidate locations. Verify runtime resolution.
- in: `backend/adoption_routes.py` — import at `backend/adoption_routes.py:L132`
- in: `backend/adoption_snapshot.py` — import at `backend/adoption_snapshot.py:L18`
- in: `tests/test_adoption_paging.py` — import at `tests/test_adoption_paging.py:L7`
- in: `tests/test_adoption_snapshot.py` — import at `tests/test_adoption_snapshot.py:L10`

## Test leads (verify actual coverage)
- `tests/test_adoption_paging.py`
- `tests/test_adoption_snapshot.py`
