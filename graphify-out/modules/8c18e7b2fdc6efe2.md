# backend/animal_paging.py

Source SHA: `51b6fd6dc8751452ac71002c8f9e15fbe9c362be`

## Purpose
Backend source; inspect actual entry points before editing.

## Modification constraints
Verify permissions, database effects, compatibility and existing tests.

## Entry points and symbols
- animal_paging.py — `backend/animal_paging.py:L1`
- Read-only catalog paging. Select ids before reading any photo payloads. — `backend/animal_paging.py:L1`
- catalog_page() — `backend/animal_paging.py:L12`
- Apply all filters and stable ordering before reading a bounded page. The caller… — `backend/animal_paging.py:L14`
- display_item() — `backend/animal_paging.py:L48`
- Do not send the original embedded image to the list. Keep existing URL-based… — `backend/animal_paging.py:L49`

## Cross-module dependency leads
- in: `backend/main.py` (calls)
- in: `backend/main.py` (imports)
- in: `scripts/measure_resource_reads.py` (calls)
- in: `scripts/measure_resource_reads.py` (imports_from)
- in: `tests/test_animal_paging.py` (calls)
- in: `tests/test_animal_paging.py` (imports_from)

## Supplemental Python import locations (source leads, not graph edges)
Showing 3 of 3 candidate locations. Verify runtime resolution.
- in: `backend/main.py` — import at `backend/main.py:L331`
- in: `scripts/measure_resource_reads.py` — import at `scripts/measure_resource_reads.py:L24`
- in: `tests/test_animal_paging.py` — import at `tests/test_animal_paging.py:L8`

## Test leads (verify actual coverage)
- `tests/test_animal_paging.py`
