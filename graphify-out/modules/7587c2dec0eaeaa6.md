# backend/clip_translate.py

Source SHA: `46ee7820c2d3120fc20651a30f12725d28bc848a`

## Purpose
Backend source; inspect actual entry points before editing.

## Modification constraints
Verify permissions, database effects, compatibility and existing tests.

## Entry points and symbols
- clip_translate.py — `backend/clip_translate.py:L1`
- Pinned offline zh->en OPUS-MT translation, isolated from the web process.… — `backend/clip_translate.py:L1`
- prepare() — `backend/clip_translate.py:L24`
- verify() — `backend/clip_translate.py:L43`
- needs_translation() — `backend/clip_translate.py:L52`
- validate_chinese_query() — `backend/clip_translate.py:L57`
- translation_source() — `backend/clip_translate.py:L67`
- translate() — `backend/clip_translate.py:L74`

## Cross-module dependency leads
- in: `backend/adoption_routes.py` (calls)
- in: `backend/adoption_routes.py` (imports)
- in: `backend/clip_release.py` (calls)
- in: `backend/clip_release.py` (imports)
- in: `backend/clip_text.py` (calls)
- in: `backend/clip_text.py` (imports)
- in: `backend/low_memory_worker.py` (calls)
- in: `backend/low_memory_worker.py` (imports)
- in: `tests/clip_text_browse_e2e.py` (calls)
- out: `backend/clip_onnx.py` (calls)
- out: `backend/clip_onnx.py` (imports)
- out: `backend/clip_onnx.py` (imports_from)
- out: `backend/clip_text.py` (calls)
- out: `backend/clip_text.py` (imports)

## Supplemental Python import locations (source leads, not graph edges)
Showing 8 of 8 candidate locations. Verify runtime resolution.
- in: `backend/adoption_routes.py` — import at `backend/adoption_routes.py:L144`
- in: `backend/clip_release.py` — import at `backend/clip_release.py:L30`
- in: `backend/clip_release.py` — import at `backend/clip_release.py:L74`
- in: `backend/clip_text.py` — import at `backend/clip_text.py:L32`
- in: `backend/low_memory_worker.py` — import at `backend/low_memory_worker.py:L101`
- in: `tests/clip_text_browse_e2e.py` — import at `tests/clip_text_browse_e2e.py:L74`
- out: `backend/clip_onnx.py` — import at `backend/clip_translate.py:L15`
- out: `backend/clip_text.py` — import at `backend/clip_translate.py:L95`

## Test leads (verify actual coverage)
- `tests/clip_text_browse_e2e.py`
