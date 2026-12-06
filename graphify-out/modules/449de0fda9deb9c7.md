# tests/bifor_low_memory_parity.py

Source SHA: `80c943eb6edce0196ac1ed2b29d89502251609c9`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- bifor_low_memory_parity.py — `tests/bifor_low_memory_parity.py:L1`
- Compare segmented FP32 execution against all 80 original Torch identity probes. — `tests/bifor_low_memory_parity.py:L1`
- main() — `tests/bifor_low_memory_parity.py:L16`

## Cross-module dependency leads
- out: `backend/adoption_showcase.py` (calls)
- out: `backend/adoption_speed.py` (uses)
- out: `backend/bifor_inference.py` (imports_from)
- out: `backend/bifor_retrieval.py` (calls)
- out: `backend/bifor_retrieval.py` (imports_from)
- out: `backend/bifor_retrieval.py` (uses)
- out: `backend/bifor_showcase_index.py` (calls)
- out: `backend/bifor_showcase_index.py` (imports_from)
- out: `backend/low_memory_runtime.py` (calls)
- out: `backend/low_memory_runtime.py` (imports_from)
- out: `backend/low_memory_worker.py` (calls)
- out: `backend/low_memory_worker.py` (imports_from)

## Supplemental Python import locations (source leads, not graph edges)
Showing 8 of 8 candidate locations. Verify runtime resolution.
- out: `backend/adoption_showcase.py` — import at `tests/bifor_low_memory_parity.py:L42`
- out: `backend/adoption_speed.py` — import at `tests/bifor_low_memory_parity.py:L43`
- out: `backend/bifor_inference.py` — import at `tests/bifor_low_memory_parity.py:L10`
- out: `backend/bifor_retrieval.py` — import at `tests/bifor_low_memory_parity.py:L11`
- out: `backend/bifor_showcase_index.py` — import at `tests/bifor_low_memory_parity.py:L12`
- out: `backend/low_memory_runtime.py` — import at `tests/bifor_low_memory_parity.py:L13`
- out: `backend/low_memory_worker.py` — import at `tests/bifor_low_memory_parity.py:L14`
- out: `backend/low_memory_worker.py` — import at `tests/bifor_low_memory_parity.py:L44`

## Test leads (verify actual coverage)
- `tests/bifor_low_memory_parity.py`
