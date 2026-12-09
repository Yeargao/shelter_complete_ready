# tests/bifor_browser.py

Source SHA: `7108dca64ceed919539a11a46160c273928193e3`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- bifor_browser.py — `tests/bifor_browser.py:L1`
- Actual app and Vite, seven widths, independently synthetic image/model fixture. — `tests/bifor_browser.py:L1`
- BiforBrowser — `tests/bifor_browser.py:L14`
- .setUp() — `tests/bifor_browser.py:L15`
- .snapshot() — `tests/bifor_browser.py:L22`
- .login() — `tests/bifor_browser.py:L25`
- .fit() — `tests/bifor_browser.py:L32`
- .review() — `tests/bifor_browser.py:L35`
- .test_seven_widths_and_confirmation() — `tests/bifor_browser.py:L54`

## Cross-module dependency leads
- in: `tests/bifor_native_browser.py` (imports)

## Supplemental Python import locations (source leads, not graph edges)
Showing 1 of 1 candidate locations. Verify runtime resolution.
- in: `tests/bifor_native_browser.py` — import at `tests/bifor_native_browser.py:L22`

## Test leads (verify actual coverage)
- `tests/bifor_browser.py`
- `tests/bifor_browser_fixture.py`
- `tests/bifor_native_browser.py`
