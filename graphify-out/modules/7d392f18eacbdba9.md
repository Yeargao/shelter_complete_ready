# backend/adoption_snapshot.py

Source SHA: `93e9fc5329323c97881e7103e2b0b5315bd25c74`

## Purpose
Backend source; inspect actual entry points before editing.

## Modification constraints
Verify permissions, database effects, compatibility and existing tests.

## Entry points and symbols
- adoption_snapshot.py — `backend/adoption_snapshot.py:L1`
- Small process-local ranked snapshots; no image bytes, inference or DB writes. A… — `backend/adoption_snapshot.py:L1`
- .page() — `backend/adoption_snapshot.py:L115`
- .discard() — `backend/adoption_snapshot.py:L140`
- .close() — `backend/adoption_snapshot.py:L145`
- SnapshotExpired — `backend/adoption_snapshot.py:L22`
- SnapshotCapacity — `backend/adoption_snapshot.py:L25`
- session_key() — `backend/adoption_snapshot.py:L29`
- RevisionWatch — `backend/adoption_snapshot.py:L33`
- .__init__() — `backend/adoption_snapshot.py:L34`
- ._identity() — `backend/adoption_snapshot.py:L46`
- ._version() — `backend/adoption_snapshot.py:L50`
- .check() — `backend/adoption_snapshot.py:L53`
- .close() — `backend/adoption_snapshot.py:L60`
- _Entry — `backend/adoption_snapshot.py:L65`
- SnapshotStore — `backend/adoption_snapshot.py:L73`
- .__init__() — `backend/adoption_snapshot.py:L74`
- ._drop() — `backend/adoption_snapshot.py:L82`
- ._prune() — `backend/adoption_snapshot.py:L85`
- .publish() — `backend/adoption_snapshot.py:L91`

## Cross-module dependency leads
- in: `backend/adoption_routes.py` (calls)
- in: `backend/adoption_routes.py` (imports)
- in: `backend/adoption_routes.py` (imports_from)
- in: `backend/adoption_routes.py` (uses)
- in: `tests/test_adoption_snapshot.py` (calls)
- in: `tests/test_adoption_snapshot.py` (imports_from)
- in: `tests/test_adoption_snapshot.py` (uses)
- out: `backend/adoption_paging.py` (calls)
- out: `backend/adoption_paging.py` (imports)
- out: `backend/adoption_paging.py` (imports_from)

## Supplemental Python import locations (source leads, not graph edges)
Showing 3 of 3 candidate locations. Verify runtime resolution.
- in: `backend/adoption_routes.py` — import at `backend/adoption_routes.py:L134`
- in: `tests/test_adoption_snapshot.py` — import at `tests/test_adoption_snapshot.py:L11`
- out: `backend/adoption_paging.py` — import at `backend/adoption_snapshot.py:L18`

## Test leads (verify actual coverage)
- `tests/test_adoption_snapshot.py`
