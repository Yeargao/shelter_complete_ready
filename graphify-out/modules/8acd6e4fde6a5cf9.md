# backend/cleanup_long_stay.py

Source SHA: `6561f0e3c4a5ac12fb684079c31b9c19cecf75b6`

## Purpose
Backend source; inspect actual entry points before editing.

## Modification constraints
Verify permissions, database effects, compatibility and existing tests.

## Entry points and symbols
- cleanup_long_stay.py — `backend/cleanup_long_stay.py:L1`
- Optional cleanup of legacy long-stay task records. Dry run unless --apply.… — `backend/cleanup_long_stay.py:L1`
- main() — `backend/cleanup_long_stay.py:L8`

## Cross-module dependency leads
- in: `backend/agent_evaluation.py` (indirect_call)

## Test leads (verify actual coverage)
- No direct static match; consult browser-acceptance or relevant topic index.
