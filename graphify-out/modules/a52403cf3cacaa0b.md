# backend/adoption_showcase.py

Source SHA: `97f868c576ca484b5175974d9da363ee2bb2feac`

## Purpose
Backend source; inspect actual entry points before editing.

## Modification constraints
Verify permissions, database effects, compatibility and existing tests.

## Entry points and symbols
- adoption_showcase.py — `backend/adoption_showcase.py:L1`
- Read-only adoption-speed adapter for a separately authorized showcase copy. No… — `backend/adoption_showcase.py:L1`
- fingerprint() — `backend/adoption_showcase.py:L23`
- load_reviews() — `backend/adoption_showcase.py:L27`
- verified_review() — `backend/adoption_showcase.py:L49`
- profile() — `backend/adoption_showcase.py:L53`
- ShowcaseAdoptionService — `backend/adoption_showcase.py:L65`
- .__init__() — `backend/adoption_showcase.py:L66`
- .public_questionnaire() — `backend/adoption_showcase.py:L70`
- .recommendations() — `backend/adoption_showcase.py:L76`

## Cross-module dependency leads
- in: `backend/adoption_routes.py` (calls)
- in: `backend/adoption_routes.py` (imports)
- in: `backend/bifor_showcase_seed.py` (calls)
- in: `backend/bifor_showcase_seed.py` (imports)
- in: `backend/bifor_showcase_seed.py` (imports_from)
- in: `backend/bifor_showcase_seed.py` (uses)
- in: `tests/bifor_low_memory_parity.py` (calls)
- in: `tests/test_adoption_score_cache.py` (imports_from)
- in: `tests/test_adoption_showcase.py` (calls)
- in: `tests/test_adoption_showcase.py` (imports_from)
- in: `tests/test_adoption_showcase.py` (uses)
- out: `backend/adoption_priority_policy.py` (calls)
- out: `backend/adoption_priority_policy.py` (imports)
- out: `backend/adoption_priority_policy.py` (imports_from)
- out: `backend/adoption_speed.py` (calls)
- out: `backend/adoption_speed.py` (imports)
- out: `backend/adoption_speed.py` (imports_from)

## Supplemental Python import locations (source leads, not graph edges)
Showing 9 of 9 candidate locations. Verify runtime resolution.
- in: `backend/adoption_routes.py` — import at `backend/adoption_routes.py:L66`
- in: `backend/adoption_score_cache.py` — import at `backend/adoption_score_cache.py:L117`
- in: `backend/adoption_score_cache.py` — import at `backend/adoption_score_cache.py:L141`
- in: `backend/bifor_showcase_seed.py` — import at `backend/bifor_showcase_seed.py:L18`
- in: `tests/bifor_low_memory_parity.py` — import at `tests/bifor_low_memory_parity.py:L42`
- in: `tests/test_adoption_score_cache.py` — import at `tests/test_adoption_score_cache.py:L17`
- in: `tests/test_adoption_showcase.py` — import at `tests/test_adoption_showcase.py:L11`
- out: `backend/adoption_priority_policy.py` — import at `backend/adoption_showcase.py:L12`
- out: `backend/adoption_speed.py` — import at `backend/adoption_showcase.py:L11`

## Test leads (verify actual coverage)
- `tests/bifor_low_memory_parity.py`
- `tests/test_adoption_score_cache.py`
- `tests/test_adoption_showcase.py`
