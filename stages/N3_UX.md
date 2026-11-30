# N3 UI/UX independent development and acceptance

## 異常回報醫療與證據（Draft PR #11）

員工維持原工作台三欄及回報表單，管理者在資源配置查看私有證據照片、補登／日期變更／爭議作廢預覽，逐項選擇並確認。新增隔離瀏覽器案例（0415f034）以員工表單上傳 JPEG、管理者先核實事實再批准，檢查正式醫療列與不可變原回報；測試結果另見 TEST_EVIDENCE。無關 UI 不改，人工 UX 與完整 N3 最終驗收仍待獨立審查。


User instructed early N3 start on 2026-11-29; N2 remains IN_PROGRESS, NF NOT_STARTED. Fixed before source: 2e70a6fd1383fe923070b869433e510342f409a9. No frontend changes in the baseline increment. Capture the manager dashboard, animal list/detail, resources, health and caregiver workbench at 360/390/768/1024/1280/1440 widths; collect screenshots, layout/overflow, visible control sizes and document load timing. Include chat open state for both roles. These are diagnostics, not full WCAG certification. Use real isolated HTTP and browser regression for mobile assignment and desktop drag; preserve formal server validation and care colors. Prioritize mobile assignment panel discoverability, explicit selected state, focus restoration and error feedback. Do not change unrelated UI. Preserve historical N2 zero-pixel test separately; compare intended N3 changes against new fixed baseline without masking. No production DB, paid model or deployment. Remaining: per-page evidence and interaction/keyboard testing, contrast and accessibility review, performance and final acceptance.

## N3-01: manager assignment and caregiver report interaction
Selected pool task exposes pressed state and focus, mobile sheet shows valid dates/time slots and duration, explicitly disables invalid placement and duplicate submission, and restores the initiating control after cancel. Touch drag is disabled while desktop drag geometry remains unchanged; server API unchanged. Caregiver body-mounted report dialog gets initial focus, Tab wrapping, Escape/cancel restoration and mobile touch controls; nested camera dialog retains its existing behavior. Two additional real-browser tests cover mobile assignment/cancel and caregiver keyboard cancel (no write). Initial page appearance and task colors are unchanged. These changes are submitted for CI, not yet certified.

## N3-02: navigation, shared tokens and animal workflow
Named navigation and current-page title, keyboard skip link, route-change focus, active animal parent and compact rail labels; original role routes and server permissions unchanged. Common text/muted/primary/focus/border/surface/radius tokens and darker metadata/health category text, not task palette changes. Animal list announces result count, preserves URL filters, adds accessible scroll region and native modal departure confirmation with cancel/focus restoration and pending protection. Dashboard priority label avoids 高. Expanded six-width capture to create, both roles' animal pages, AI and model evaluation: 78 pairs expected, with unmasked PNG diffs, landmark geometry, small target diagnostics and navigation timing. New outer overflow fails the gate. Historical N2 zero-pixel workflow replays fixed N2 source 2e70a6f; current N3 independent viewport evidence remains separate. N3-02 pending remote CI; N3-01 evidence in TEST_EVIDENCE.md.

## N3-03: chat, remaining page interactions and accessibility diagnostics
Chat retains a failed or stopped question without auto-retry, prevents concurrent clear/submit/confirmation, asks before clearing, preserves scroll position when reading history, adds return-to-latest and character count, names scrollable comparison tables and enlarges key controls. No API or model changes; stop does not claim server cancellation. Animal forms localize labels without changing API enum values, preserve existing sick/injured value, guard duplicate submit, camera restores focus and traps keyboard while open, readmission guards repeated submit. Evaluation tables are named keyboard-scroll regions; AI evaluation announces pending state. Shared simple link/summary targets are enlarged while dense schedule geometry remains protected. Paired 78-state axe-core 4.10.3 checks WCAG 2/2.1/2.2 A/AA tags, reports rule counts/unique page-rule-selector and incomplete checks, records page errors and prevents new serious/critical rule types per state. Automated checks are not WCAG certification. Browser regression adds both-role chat failure/clear and localized form/camera cancel. Current source CI pending. N3-E02 completed; see TEST_EVIDENCE.md.

N3-03 follow-up: correct JSX syntax caught by CI; review downloaded N3-02 screenshots at 360/390/768/1280 identified compressed tablet rail logout text and model evaluation still loading. Fix rail and explicitly wait for model evaluation settled state. Paired scripted journey measurement: manager/caregiver, 390/1280 widths, three trials each, find animal and first-use assistant guide; record real action counts and timings, not human usability evidence. Current results pending.

N3-03 final-scope supplement: actual earlier screenshots reviewed across all six widths; fix 768px brand/logout, use explicit accessible logout label, resolve footer contrast and health link target. Capture seven widths (six required + 320px supplementary) including shared login and a deterministic isolated caregiver pending task: 98 expected paired screenshots. Seed is restricted to the named disposable before/after databases. Correct browser selector to actual accessible combobox name; original test assertions remain. No changes to frozen dataset or server logic.

Evaluation environment correction: downloaded N3-03 backend logs showed `ModuleNotFoundError: No module named 'lightgbm'` in both before/after. N3 CI now installs the existing backend requirements file and Playwright; bound runner BLAS/OpenMP threads and require actual Stage 2 heading, not merely an error or loading placeholder. No model training or data modification.

## V9 regression review

PR #7 source cdbb1d8 passed 26/27 browser tests, with E2E12 failing because completion preview removed care supported by a retained injury observation. Candidate restores the backend mode distinction; original browser assertions remain unchanged. No new layout/CSS changes in this repair. Manual accessibility and independent N3 acceptance remain pending.

Backend changes now also trigger N3 responsive UX on main PRs because backend responses affect the real browser journeys. Existing viewport, pixel, accessibility and interaction assertions remain identical.


## Amendment UI candidate (PR #11)

Reuse StaffHome report dialog and existing controls for amendment submission; ResourcePage adds request history and explicit preview/review. Direct withdrawal buttons on both pages removed, backend legacy API and chatbot still outstanding. No general layout/CSS redesign. Browser run 46386049533: 24/27, three test errors (two ambiguous navigation locators, one remaining removed helper call); corrected navigation to actual resources route and retained the legacy clinical regression through its API while the legacy API remains live. New exact source CI required. Evidence references only, new photo upload and result/date approval still pending.


## PR #11 current amendment UI

StaffHome reuses reporting dialog with private evidence photos and effective/original versions. ResourcePage shows preview, explicit decisions, proven no-add and stale protection. Browser run 46394048715 succeeded; no general redesign or manual device/accessibility acceptance claimed.


## Versioned evaluation separation candidate (2026-11-30)

Source ab8693cef48b492d3d1f446c048e56dae83bda18: current operational contract is independently required at 100% and all safety assertions in offline and mock modes. The legacy v2 workflow/paired metrics and isolated evaluation test are replayed unchanged against fixed V9 source 684580d508b27da8efc5408d7f6baf86d24116e3, rather than expecting retired withdrawal behavior on the new service. Historic failures on the new source remain evidence. AI evaluation page executes the current isolated operational 189 cases, labels its policy and source digests, and uses a new cache key; semantic metrics remain explicitly scoped to the 149 annotated unchanged cases. No thresholds, original corpus, Vercel settings or real Gemini modified. New CI evidence pending; no release approval.
