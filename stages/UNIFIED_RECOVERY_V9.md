# V9: original routes, legacy migration evidence, named read capabilities

Pinned baseline main `b76aaf99d081dcda65f8b1b97dc56f677c9be4fb`, tree `f18d8105067877fc4893eb38b200e311dd6cdf9f`. Main rechecked through read-only GitHub connector in this turn. No remote mutations, CI dispatch, deployment, production database access, paid LLM or unrelated CSS changes. Previous V9 interruption left only README; full V8 ZIP restored as working basis.

## Actual work and evidence

1. Reconstructed the exact original population function `main.py` lines 750–787 (UTF-16 FNV-1a `adb575fa`); exit route lines 322–333 (`c9daa5c1`); full original `care_photos.py` Git blob `ce8c6ea89324c8e2d7ffb27be7bc5b2ff1c9c4ae`. The first two are verified excerpts, not the entire main.py. Mounted the real schedule, real population function, exit handler, photo validation/storage, and exact original catalog in a disposable SQLite fixture. Auth token store, initial core DB schema, unrelated consistency refresh, full chatbot and solver remain test boundaries. Ran three additional *unchanged* original methods from exact `test_weekly_schedule.py` AST: `test_retired_weekly_tasks_and_one_click_vaccine_reports`, `test_exit_releases_active_tasks_and_preserves_completed_report`, `test_quick_report_photo_permissions_summary_and_sync`. All pass; 20/34 original methods now executed across scoped fixtures. Do not count original methods as the whole application test suite.
2. Added `historical_recovery.py`: one-time archive for up to 19 known historical/legacy tables, per-table manifest row count and SHA256 of ordered row hashes, immutable UPDATE/DELETE triggers, savepoint, preservation of duplicate/null rows, no automatic association to a stay or physical event, no modifications to original rows. Mounted after weekly schema initialization. `GET /api/schedule/legacy-recovery/verify` is manager-only and returns counts/integrity, no raw notes or other sensitive payload. Scope is migration-time existing rows only; late-created tables captured when next observed. It is not a full history reconstruction or independent attestation. Not tested on actual historical production DB; archive size and migration runtime on real data remain to verify. No ability to promote unverified history to automatic correction was added.
3. `patch_legacy_guard.py`: actual unique anchor verified in main.py blob `8083fde49e379521453cf34f502096803767c003`. For completed positive legacy administration/dated confirmation/deworming, reject pending/removed transition (409) before old before-image and vaccine-deletion paths. Legacy positive history remains review-only; there is not yet a fully automatic correction service for pre-migration clinical rows. Existing negative/nonclinical operations unaffected by this guard. Guard snippet behavioral test passed; entire main.py not yet reconstructed or mounted. This is deliberately narrower than a universal guard against every alternative legacy or administrative write. `clinical_record_correction._scope` now checks exact task still done and same animal before any clinical date/void operation. Added genuine mounted route test: dose report + completed `更新疫苗紀錄` + bound annual pending task; amend administration date, preserve completed update report and single dose, replan annual due. First attempt exposed test fixture missing `task_vaccination_link.label`; corrected fixture to exact production DDL (not production workaround). Test passed. Executed physical downstream and unknown/shared dependencies remain manual review; no unsafe recursive void.
4. Named deterministic read capabilities in server registry: `list_correction_requests`, `query_reversal_capability`, `verify_legacy_recovery`. `chat_workflow_queries.dispatch` calls existing authorized read service, then returns provenance name and actual answer. New history query manager-only. Pinned chat_semantic registry excerpt FNV `a15984cc`, chat_agent dispatch block FNV `a3562088`; remote unique anchors and exact full blob IDs checked. Local patch syntax, registry resolution, role denial, no model exposure, dispatch under SQLite query_only all pass. Existing model schemas unchanged. Whole chat_agent.py and chat_semantic.py and real Gemini native Function Calling not loaded; no write tool or model access to protected clinical data added. Added those two files to full installer SHA preflight, so preflight now covers 12 original files (9 full local transforms and 3 excerpt-only modules). Existing documentation strict synchronization still pending.
5. `verify_browser_api.py`: actual patched api.ts transpiled, local isolated FastAPI Uvicorn app initialized, Playwright Chromium launched. Browser navigation blocked by `net::ERR_BLOCKED_BY_ADMINISTRATOR` on localhost. No browser assertion ran; browser API and visual E2E NOT accepted. No bypass attempted. Strict API TypeScript semantic check and syntax of all three full modified TS/TSX files still pass. Full React/Vite dependencies and full frontend tree unavailable; no full build attempted or claimed.

## Evidence

`core-v9.txt`: 138 methods, 137 pass, one Hypothesis skip. `package-v9.txt`: 52 pass. Total 189 pass, one skip, zero failures/errors within executed unittest suites. Counts overlap business scenarios. Browser attempt separately failed at environmental navigation gate. `syntax-results-v9.txt`: nine whole source transforms + pinned excerpts + strict API typecheck, Python compileall. `browser-api-results.txt`: browser failure. Complete original test inventory unchanged (34 methods; four contract changes from V7/V8). Only 20 original methods exercised in fixtures. No full system acceptance.

## Remaining 14 original methods

Require full real solver and/or application consistency and population integration:
- test_delayed_work_retains_before_position_and_started_work_is_fixed
- test_existing_locked_lunch_task_stays_assigned_until_optimization
- test_generation_independent_completion_and_migration
- test_injury_event_and_urgent_task_precede_multiple_ordinary_tasks
- test_intake_exit_emergency_and_priority
- test_leave_locked_infeasibility_and_stale_preview
- test_optimizer_fills_more_minutes_when_tasks_compete
- test_overdue_health_followup_returns_to_pool_only_after_preview
- test_rolling_preview_crosses_sunday_to_complete_seven_days
- test_single_plan_commits_assignments_for_all_seven_days

Require full chatbot app and its mocked native function transport:
- test_chat_live_queries_scopes_and_session_context
- test_chat_mocked_gemini_is_deidentified_and_degrades
- test_chat_native_tool_call_validated_read_only_dispatch
- test_chat_structured_dates_synonyms_and_signed_followup

## Remaining gates / blockers

- Full source still unavailable (git ls-remote failed DNS). No complete main.py, chat_agent.py, chat_semantic.py or 424-blob tree in local runtime. Original hashes/anchor checks do not establish complete application loading. Full preflight and all original tests only after obtaining pinned source ZIP or exact checkout. No remote branch/commit/Actions because independent deployment disablement cannot be verified.
- OR-Tools, Hypothesis, Graphify and google-genai missing; full React dependencies missing, npm cache lacks required packages. Do not substitute an optimizer or fake model. Chromium exists, but local navigation blocked by administrator policy. Browser script may run in an authorized local environment.
- Actual historical DB migration must be rehearsed on a disposable authorized copy with schema/row counts, snapshot integrity and rollback checks; historical ambiguities/physical dependency chains require evidence and manual review. Archive only is not a completed clinical correction path for pre-migration records. Remaining direct writer paths require complete app audit.
- Graphify: original GRAPHIFY.md says only Git committed allowlisted blobs and fixed upstream `5d962d2da8a9d8f50d632aaa8686d63dcf2450ff`. Need a complete local checkout and local commit before rebuilding. No generated graph or metadata forged. Old index stale for candidate. Strict document synchronization and N2/N3 acceptance remain.
- Full 32 requirement scenarios, all original regressions, complete app load, complete frontend tsc/Vite/Vitest, actual E2E, full Function Calling, actual history migration, formal properties, CI remain open. 20/34 original regression methods is not 20/32 business requirements.
