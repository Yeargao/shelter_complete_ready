# Unified recovery V8: complete pinned regression source and strict API typecheck

## Pinned baseline / scope

GitHub main baseline `b76aaf99d081dcda65f8b1b97dc56f677c9be4fb`, tree `f18d8105067877fc4893eb38b200e311dd6cdf9f`. V8 supersedes V7, which completed all eight originally changed production source transformations and fixed four original test contracts. The V7 stage/evidence is retained, including previous failures. No application rewrite, unrelated CSS/layout change, production data, remote write, Actions dispatch or deployment.

- Reconstructed the complete `tests/test_weekly_schedule.py` (48,933 bytes) from the GitHub connector and verified the Git blob `c8b98f09803d1cfb272cc4afd873b753ff3a899b`. Applied the exact cumulative transform to the whole file and parsed its AST. Original/patched inventories both contain 34 test methods; exactly four method ASTs changed, no methods removed. The added helper enforces the approved factual-review and compensation contract (V7 evidence).
- Recovered `main.py` schedule helpers at lines 499–500, 548–550, 746–748, 795, 797–808, 835–836, 838, excerpt digest `4b674d93` (UTF-16 FNV-1a verified from connector). The actual TASK_CATALOG, staff row formatter, shift break merge, quarter conversion and month calculation are used in the stronger HTTP fixture. This is not a full main.py source reconstruction; its full blob is still required before final application.
- Executed 17 original test methods extracted directly from the SHA-verified patched AST (13 unchanged, four contract-updated), including all 34 legal care outcome subtests. Actual mounted schedule, recovery routes, schema, reversal, workflow and graph code; actual catalog and shift helpers; disposable SQLite and test client. The app/auth token store, initial database seed, task population, unrelated refresh, LLM/chat/photo/solver boundaries remain fixtures. No claims of full original suite success. These 17 methods overlap earlier package tests; counts are test executions, not unique business requirements.
- Fixed a real UI integration error: the staff `申請更正` button had used the immediate `can_correct` permission flag to pick completion vs correction. It now submits explicit correction intent; the existing management approval gate remains unchanged. Manager queue displays requested mode and invalidates the care-facts cache on refresh. These are scoped UI source changes only, not browser-tested; static guard prevents regressing to the incorrect expression.
- Verified complete transformed API module with actual `frontend/src/types/index.ts` (blob `46099578ebbdf594fc9d6a2f67202bddb2427853`) and actual `frontend/tsconfig.json` (blob `76c9d324e763744d67bfec1451c4049ebabe11f4`), strict tsc 5.8.3 semantic check passed. Only `ImportMeta.env.VITE_API_URL` declaration is a fixture because Vite dependency is unavailable. All three modified full TS/TSX files parse without syntax diagnostics. This is NOT complete React semantic check or Vite build.

## Reproduction / evidence

From V8 root: `python verify_exact_sources.py`; `python verify_api_typecheck.py`; `python -m unittest discover -s tests -v`; `python -m unittest discover -s package_tests -v`; `python -m compileall -q backend tests package_tests`. All use local files. `test-results.txt`: 132 core methods (131 passed, one Hypothesis skipped); 45 package methods (all passed), including 17 actual original methods plus two source-scope checks. 176 pass / 1 skip overall; no failures/errors. `pinned-initial.txt` records 17 passed with exact production catalog before V8 scoped frontend patch. `syntax-results.txt` contains the nine exact full-file transformation checks (eight production files and the complete original test file), earlier pinned excerpts and API typecheck. Full original baseline source retained in `verification_sources/test_weekly_schedule.py`.

## Remaining original test methods (not executed by V8 exact-catalog fixture)

- `test_chat_live_queries_scopes_and_session_context`
- `test_chat_mocked_gemini_is_deidentified_and_degrades`
- `test_chat_native_tool_call_validated_read_only_dispatch`
- `test_chat_structured_dates_synonyms_and_signed_followup`
- `test_delayed_work_retains_before_position_and_started_work_is_fixed`
- `test_existing_locked_lunch_task_stays_assigned_until_optimization`
- `test_exit_releases_active_tasks_and_preserves_completed_report`
- `test_generation_independent_completion_and_migration`
- `test_injury_event_and_urgent_task_precede_multiple_ordinary_tasks`
- `test_intake_exit_emergency_and_priority`
- `test_leave_locked_infeasibility_and_stale_preview`
- `test_optimizer_fills_more_minutes_when_tasks_compete`
- `test_overdue_health_followup_returns_to_pool_only_after_preview`
- `test_quick_report_photo_permissions_summary_and_sync`
- `test_retired_weekly_tasks_and_one_click_vaccine_reports`
- `test_rolling_preview_crosses_sunday_to_complete_seven_days`
- `test_single_plan_commits_assignments_for_all_seven_days`

## Still blocked / acceptance order

1. Complete original main.py and full pinned repository checkout: Git DNS and public raw/ZIP download failed again. No source hashes bypassed. Source tree still 424 blobs; only the stated exact source files and excerpts reconstructed. V8 includes the earlier API recovery script and pinned archive installer, neither has successfully retrieved the full remote tree in this environment.
2. Full genuine app setup and original weekly suite, actual CP-SAT/OR-Tools, real photo service, all existing Chatbot regressions, Hypothesis (missing dependency), and the original 32 requirement scenarios. The 34 care outcome subtests and 34 original test methods are different counts; neither replaces the 32 requirement scenarios.
3. Full React `npm ci`, `tsc` + Vite build, Vitest, browser desktop/mobile/E2E. Current typecheck covers only API module and project domain types. Test fixture boundaries cannot certify production runtime behavior.
4. Graphify rebuild from candidate local commit, document_sync strict acceptance and complete documentation authorities; candidate graph remains stale. Existing upstream research/N2/N3 acceptance requirements not changed. GitHub Actions only after independently ensuring Vercel deployment cannot occur; no remote mutations now. All historical unverified data and ambiguous/started medical dependencies remain conservative review-only; full clinical amendment of executed downstream and event sourcing of all application state are not finished.

No claim of full seven-stage acceptance. Exact candidate production SHA does not exist on remote. Baseline remained the pinned source used by V7/V8; no new deployment requested.
