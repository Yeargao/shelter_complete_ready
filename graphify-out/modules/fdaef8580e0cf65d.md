# tests/test_recovery_photo_inventory.py

Source SHA: `dc9e53c734220358f285f0c89522df0994d61b4f`

## Purpose
Regression or research test code.

## Modification constraints
Do not alter frozen fixtures or acceptance thresholds to pass a failure.

## Entry points and symbols
- test_recovery_photo_inventory.py — `tests/test_recovery_photo_inventory.py:L1`
- Isolated fixtures only; inventory is never a deletion capability. — `tests/test_recovery_photo_inventory.py:L1`
- .test_read_snapshot_required_remote_rejected() — `tests/test_recovery_photo_inventory.py:L100`
- .test_root_symlink_rejected() — `tests/test_recovery_photo_inventory.py:L110`
- AutomaticInventoryTests — `tests/test_recovery_photo_inventory.py:L119`
- .test_automatic_daily_summary_is_read_only_and_has_no_keys() — `tests/test_recovery_photo_inventory.py:L122`
- .test_automatic_scope_disabled_remote_and_missing_root() — `tests/test_recovery_photo_inventory.py:L144`
- InventoryTests — `tests/test_recovery_photo_inventory.py:L15`
- .test_automatic_inventory_incomplete_scan_preserves_unknown() — `tests/test_recovery_photo_inventory.py:L158`
- .setUp() — `tests/test_recovery_photo_inventory.py:L16`
- .file() — `tests/test_recovery_photo_inventory.py:L31`
- .scan() — `tests/test_recovery_photo_inventory.py:L38`
- .test_live_history_recent_and_unobserved() — `tests/test_recovery_photo_inventory.py:L48`
- .test_missing_schema_protects_unknown() — `tests/test_recovery_photo_inventory.py:L60`
- .test_symlink_and_hardlink_never_followed() — `tests/test_recovery_photo_inventory.py:L68`
- .test_bounds_and_unscanned_value_protect_unknown() — `tests/test_recovery_photo_inventory.py:L78`
- .test_entry_limit_and_cell_limit() — `tests/test_recovery_photo_inventory.py:L85`
- .test_aggregate_text_byte_limit() — `tests/test_recovery_photo_inventory.py:L93`

## Cross-module dependency leads
- out: `backend/care_photos.py` (calls)
- out: `backend/care_photos.py` (imports_from)
- out: `backend/care_photos.py` (uses)

## Supplemental Python import locations (source leads, not graph edges)
Showing 1 of 1 candidate locations. Verify runtime resolution.
- out: `backend/care_photos.py` — import at `tests/test_recovery_photo_inventory.py:L12`

## Test leads (verify actual coverage)
- `tests/test_recovery_photo_inventory.py`
