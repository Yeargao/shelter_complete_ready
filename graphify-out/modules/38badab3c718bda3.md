# tests/test_adoption_petmatch.py

Source SHA: `094ceb6849f3301851d56e61d864648917246a63`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_adoption_petmatch.py — `tests/test_adoption_petmatch.py:L1`
- PetMatch contract tests; fixture pairs are not research evidence. — `tests/test_adoption_petmatch.py:L1`
- PetMatchTests — `tests/test_adoption_petmatch.py:L10`
- .setUp() — `tests/test_adoption_petmatch.py:L11`
- .test_unrestricted_and_hard_constraints() — `tests/test_adoption_petmatch.py:L14`
- .test_validation_and_order() — `tests/test_adoption_petmatch.py:L20`
- .test_complete_rows_only() — `tests/test_adoption_petmatch.py:L26`

## Cross-module dependency leads
- out: `backend/petmatch.py` (calls)
- out: `backend/petmatch.py` (imports_from)

## Supplemental Python import locations (source leads, not graph edges)
Showing 1 of 1 candidate locations. Verify runtime resolution.
- out: `backend/petmatch.py` — import at `tests/test_adoption_petmatch.py:L8`

## Test leads (verify actual coverage)
- `tests/test_adoption_petmatch.py`
