# backend/adoption_showcase.py

Source SHA: `9146bded7fe237d8c5611ec427d6b551a9736195`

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
Showing 4 of 4 candidate locations. Verify runtime resolution.
- in: `backend/adoption_routes.py` — import at `backend/adoption_routes.py:L44`
- in: `tests/test_adoption_showcase.py` — import at `tests/test_adoption_showcase.py:L11`
- out: `backend/adoption_priority_policy.py` — import at `backend/adoption_showcase.py:L12`
- out: `backend/adoption_speed.py` — import at `backend/adoption_showcase.py:L11`

## Test leads (verify actual coverage)
- `tests/test_adoption_showcase.py`
