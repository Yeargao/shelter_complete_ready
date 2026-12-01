# backend/cleanup_long_stay.py

Source SHA: `bde1b382aa460c8754d93e41d299446dfb3c0277`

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
