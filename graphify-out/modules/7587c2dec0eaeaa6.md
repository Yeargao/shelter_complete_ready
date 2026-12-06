# backend/clip_translate.py

Source SHA: `80c943eb6edce0196ac1ed2b29d89502251609c9`

## Purpose
Backend source; inspect actual entry points before editing.

## Modification constraints
Verify permissions, database effects, compatibility and existing tests.

## Entry points and symbols
- clip_translate.py — `backend/clip_translate.py:L1`
- Pinned offline zh->en OPUS-MT translation, isolated from the web process.… — `backend/clip_translate.py:L1`
- prepare() — `backend/clip_translate.py:L21`
- verify() — `backend/clip_translate.py:L40`
- needs_translation() — `backend/clip_translate.py:L49`
- translate() — `backend/clip_translate.py:L52`

## Cross-module dependency leads
- in: `backend/adoption_routes.py` (calls)
- in: `backend/adoption_routes.py` (imports)
- in: `backend/clip_release.py` (calls)
- in: `backend/clip_release.py` (imports)
- in: `backend/clip_text.py` (calls)
- in: `backend/clip_text.py` (imports)
- in: `backend/low_memory_worker.py` (calls)
- in: `backend/low_memory_worker.py` (imports)
- out: `backend/clip_onnx.py` (calls)
- out: `backend/clip_onnx.py` (imports)
- out: `backend/clip_onnx.py` (imports_from)

## Supplemental Python import locations (source leads, not graph edges)
Showing 6 of 6 candidate locations. Verify runtime resolution.
- in: `backend/adoption_routes.py` — import at `backend/adoption_routes.py:L129`
- in: `backend/clip_release.py` — import at `backend/clip_release.py:L30`
- in: `backend/clip_release.py` — import at `backend/clip_release.py:L74`
- in: `backend/clip_text.py` — import at `backend/clip_text.py:L29`
- in: `backend/low_memory_worker.py` — import at `backend/low_memory_worker.py:L101`
- out: `backend/clip_onnx.py` — import at `backend/clip_translate.py:L12`

## Test leads (verify actual coverage)
- No direct static match; consult browser-acceptance or relevant topic index.
