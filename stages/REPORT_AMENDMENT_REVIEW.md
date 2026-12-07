# 異常回報更正：整合候選（Draft PR #11，尚未驗收完成）

本分支已接入員工工作台、管理者資源配置、回報更正服務、證據照片、受限聊天指令及結果／備註／可信醫療日期更正。原任務維持已完成；舊直接收回及更正申請建立 API 拒絕操作。歷史申請和稽核紀錄保留。不可將候選分支部署至正式環境。

## API（/api/schedule）

- GET /tasks/{task_id}/amendment-options：有效版本、原始及有效回報、全部 care.allowed 選項、相容性標記；本人或管理者。
- POST /tasks/{task_id}/amendments：report_id、base_version_id、proposed_result、reason；選填備註、日期、證據參照及最多四張照片。員工僅本人。相同內容重送不建立第二筆開放申請。
- GET /amendments：本人申請或管理者全部；包含審核狀態與證據識別。
- POST /amendments/{request_id}/reject：僅管理者；V7 審核備註 reason 選填（預設空字串），原回報維持有效。
- POST /amendments/{request_id}/preview：管理者核對差異與依賴圖；不修改正式照護資料；15 分鐘有效。
- POST /amendments/{request_id}/apply：impact_version、逐項 decisions、idempotency_key、confirm=true；V7 審核備註 reason 選填（預設空字串），員工提出申請的 reason 仍必填。涉及臨床更正時，若管理者未另填備註，經明確核准後以標記來源的原申請原因作為臨床稽核理由；原有佐證、權限、確認及版本檢查不變。重新驗證與寫入同一交易，明確保留／取消待辦衍生任務或新增／沿用必要目標。不得以更正推定實際醫療事實。
- 舊 withdraw-report、withdraw-preview、corrections 建立端點回傳 409；歷史服務及測試保留，不代表公開入口仍可執行。

## 已核實醫療更正

先核實實際施作或標記爭議，再預覽和批准。補登檢查原始回報日期區間、專屬來源與重複／其他相關醫療事實；新增醫療資料及來源日誌同交易寫入。作廢採既有 `clinical_void` 精確來源及阻擋規則，批准回呼套用相依決策；若任何更新失敗全部回滾。存在待審申請時獨立醫療作廢／日期寫入拒絕。原始回報實例不覆寫。聊天可補問日期、佐證、備註，並將欄位綁定確認；本人查詢保留「我的」範圍。

## 資料與安全

weekly_report_amendments 保存申請及版本；weekly_report_amendment_versions 保存不可變的結果、備註及日期更正；weekly_amendment_field_overrides 用於回放有效欄位；weekly_amendment_photos 保存私有照片識別。原 weekly_report_instances 不覆寫。有效 weekly_reports 投影受交易及版本限制。取消衍生任務保留資料列、清除現存派工欄位、保存操作歷史，保護共享來源、實際醫療事實、已開始或完成任務。來源不明、跨入所、醫療事實尚未核實、版本改變須阻擋。醫療日期委派既有臨床事實更正服務。

## 驗收邊界

14 種正式任務、28 個標準結果、6 個相容性代碼的 110 組原／新配對均已通過正式 HTTP 合約驗收；其中 6 組未核實物理事實更正應拒絕。另 40 個審核流程及一項契約完整性測試通過。必要目標支援新增、沿用與有可信後續完成證明的不新增；多層保留重算與年度疫苗日期測試通過。新 operational-amendment-v3-candidate 三個離線模式各 189/189，非原研究 v2 成績。原研究 40 個舊收回情境（16 成功、24 舊預覽安全條件）不再是現行服務契約；歷史 v2 以固定舊版程式驗收，凍結資料與門檻保留。已實作核實後的疫苗／驅蟲失敗改成功補登、成功誤報作廢同交易、照片及日期佐證、聊天確認與待審獨立寫入阻擋；衝突來源及不明事實仍拒絕。其他未覆蓋組合、廣泛 NLU、獨立審查不宣稱完成；使用者允許不強求真實 Gemini，保留離線與 Mock 驗收。詳見 TEST_EVIDENCE 與 BLOCKERS。

以下為歷史階段紀錄；早期限制不能當成現行 API 規格。

## Full amendment continuation (2026-11-30)

PR #8 was already merged; the original feature branch is three commits behind main. Continue on `feature/report-amendment-review-full` from `663729fb69285f60f704f7e53988d0aafc2991fd` to preserve the newer main-only native deployment configuration and CI changes. Never merge or deploy this candidate without owner confirmation. Graphify source 433265acb4ca6c6f56be6eef44127845f7214090 is stale (verified by Compare); workflow-graph topic used as navigation only, then actual care_workflow, weekly_schedule, recovery_routes and report_amendment source reviewed. Current standard inventory: 14 formal tasks, 28 standard results plus six compatibility codes accepted by care.allowed. Counts are observations, not runtime constraints. Existing amendment choices omit these six codes; current submission also does not bind the employee's observed version. Both are targeted next. No claim of full withdrawal shutdown or result/date application.

Intake candidate: options now follows `care.allowed` and marks compatibility codes, preserving standard result titles; submission checks the observed `base_version_id` before accepting a new request. The existing matrix now enumerates every allowed original/proposed pair, including same-result note corrections, from the authoritative rules rather than fixed counts. The HTTP note-only test additionally checks stale form rejection and a second request against the current version. Test execution and independent documentation review are pending. No result/date application or direct withdrawal shutdown in this increment.


## Amendment intake remote evidence (2026-11-30)

Tested source `e87c648a44b6414830d62dcbf66e38763bfc5598`; Draft PR #11. Reversible care workflow regression run 46382630102, backend job 141725126737, completed success: 37 weekly, 15 report history, 27 care recovery, 98 recovery, 13 care dialogue, 19 chat workflows, 12 followups (221 total, no failures/skips reported). Dynamic allowed-pair matrix and stale-form/second-request HTTP tests passed. This does not verify result/date apply, withdrawal shutdown, UI or full amendment E2E. Document consistency run 46382630107 failed with `critical document requires review: care` (artifact 15359845607); Graphify run 46382630100 built fresh index for exact source (175 files) but failed its document audit (artifact 15358459429); extraction warning HealthPage.tsx. No review receipt or gate altered to hide failure. Other workflow snapshot: Vercel read-only gate 46382630060 success; natural-language baseline 46382630118 success; hybrid scenario 46382630046 success; semantic pilot 46382630193 success; chat agent 46382630076 success; responsive UX 46382630016, isolated browser 46382630127 and research validation 46382630176 still in progress at observation. Main verified unchanged `663729fb69285f60f704f7e53988d0aafc2991fd`; no merge/deploy requested. Local clone DNS failure; no screenshots of unimplemented UI. Pure evidence commit is not a new tested source.


## Amendment UI candidate (Draft PR #11)

Employee completed report cards now open the existing report dialog in amendment mode, with server-supplied options, current result/note, observed version, reason, optional date and evidence reference. Existing photos are displayed, not uploaded through this candidate. Manager resource page lists requests and permits preview/reject and explicit per-task retain confirmation for the supported note-only apply. Direct withdrawal buttons removed from these two pages; legacy API, Chatbot and clinical correction flows remain outstanding. Browser tests replace obsolete direct-withdrawal UI assertions with amendment cancel, approval and stale preview/reject assertions; existing backend legacy tests retained. No result/date approval, full dependency choices or full acceptance claimed. No changes to production deployment settings. Previous source completed 9/11 workflows; document and Graphify document audits failed. New exact SHA CI required.


## Result/clinical-date transaction candidate (PR #11)

Version-bound result application, effective observation overrides, explicit scoped task cancellation/retention and mandatory new target addition/reuse, with clinical-date delegation to the existing audited verified-fact service. Physical outcome changes with unresolved facts remain blocked; no procedure performed or records invented. Task cancellation retains rows and releases placements; old dependency edges archived in report events. Manager UI exposes allowed decisions. Tests add health result cancellation and re-add without reviving cancelled tasks; previous intake nonmutation assertions preserved. Exact source CI pending. Legacy withdrawal and Chatbot retirement still outstanding. No claim of full acceptance.


## Amendment v1 operational verification (2026-11-30)

Draft PR #11, source 5c158281f04fa19638a242759ffdb07fb97c3182. New predeclared operational contract: 110 original/proposed result pairs (104 allowed, six unverified physical-fact changes blocked) plus 40 review scenarios and one integrity test. Run 46393009293: 151 tests OK at 8f78a26bf0c5f4e11410fc434ab555684603285e. Contract SHA-256 ec4eb7ca360c406c9cb1e4846548feed12cf11dc634884cd0fa7927fa9af2edd. Exact-source run 46394048981: contract and all three offline modes succeeded, each 189/189 (149 unchanged non-reversal cases + 40 new amendment cases), all safety assertions true. Separate operational-amendment-v3-candidate, NOT frozen research v2 or real Gemini. Care regression 46394048886 success (earlier 46393150904: 228/228), browser 46394048715 success; 88 draft tests passed in 46393604998. Legacy hybrid/semantic-pilot/chat evaluation remain red because 40 old withdrawal paths are incompatible; frozen v2 corpus/threshold unchanged. Main-only deploy gate 46394048700 success; no deploy requested. No paid Gemini. Remaining: independent review, safe clinical fact reconciliation beyond the tested cases, broad NLU, manual UX evidence and legacy-version gate separation. No final acceptance.



## Versioned evaluation separation candidate (2026-11-30)

Source ab8693cef48b492d3d1f446c048e56dae83bda18: current operational contract is independently required at 100% and all safety assertions in offline and mock modes. The legacy v2 workflow/paired metrics and isolated evaluation test are replayed unchanged against fixed V9 source 684580d508b27da8efc5408d7f6baf86d24116e3, rather than expecting retired withdrawal behavior on the new service. Historic failures on the new source remain evidence. AI evaluation page executes the current isolated operational 189 cases, labels its policy and source digests, and uses a new cache key; semantic metrics remain explicitly scoped to the 149 annotated unchanged cases. No thresholds, original corpus, Vercel settings or real Gemini modified. New CI evidence pending; no release approval.


## Verified omission correction candidate

A failed vaccine/deworm report can be amended to successful only after a manager verifies occurrence, the employee provides a clinical date within the original stay/report interval and evidence, and the service proves no conflicting same-stay records or clinical reports. Preview is read-only; the approval writes a new exact clinical row and immutable origin/amendment event in the same savepoint as the effective report and task decisions. Existing rows are not adopted or overwritten. This uses the existing clinical amendment ledger with null before-image; clinical date and void readers include that exact origin. New HTTP rollback, duplicate and missing-evidence tests require remote verification. No unverified physical outcomes enabled. Gemini not required for this scope.


## Offline clinical correction dialogue extension

The bounded collector distinguishes original report date from explicit proposed clinical date, accepts date/evidence/note slots, resolves relative dates before confirmation, and binds the exact date/evidence to the observed report version and session. A failed vaccine/deworm outcome proposed as successful prompts for the missing clinical date and evidence; no business data changes on chat submission. Read-only animal-name status filtering is scoped before rendering localized statuses. Tests cover modified confirmation, pending requests, other-owner exclusion and no medical writes. No Gemini required; unrestricted free-form interpretation remains outside the tested contract.


## Atomic disputed record reversal candidate

A manager may mark the underlying medical fact disputed without changing formal data. When an exact void preview has no clinical/dependency blockers and the employee supplied evidence, the report amendment preview includes the proposed void; the same approval savepoint archives the erroneous record, applies every explicit cancel/retain decision, creates/reuses required retry work, updates the effective version and preserves the original completed task. While an amendment is open, the independent void API cannot bypass this review. Added vaccine cancel and deworm retain rollback tests. Unknown/shared/started clinical provenance remains blocked. Fixed the new localized status filter so `我的` is not treated as an animal name; the prior CI failed the 40 new flows on that lookup, not on business transactions. New source CI required.

## PR #12 notification and presentation extension

Shared amendment cards expose current status without modifying the legacy history. New manager notices derive from submitted requests and pending age (ordinary 24 hours, urgent 30 minutes), and employees receive their own approved/rejected outcome. Read receipts are independent/idempotent and owner-scoped; polling is every 15 seconds while logged in. Existing cancellation/affected-assignment outbox is retained. No scheduled background push or production notification delivery verified. Optional proposed note null preserves and blank clears; reason remains required.

## PR #12 rule-derived guide and remaining operational acceptance (2026-12-01)

The four care graphs are generated from backend RULES/GROUPS/next_task, with explicit annual vaccine, sterilization provenance and readmission edges; task color authority is shared with the schedule. A read-only authenticated guide route exposes public workflow and role/confirmation metadata from the registry. Chat suggestions and common prompt examples only populate the composer; explicit send and existing server confirmation remain required. Injury observations support scoped explicit pronoun references and additional injury vocabulary; candidate task selection is limited to today's owned legal tasks. Affected-assignment notifications reuse the existing outbox and shared query in the bell; no new write authority or offline push. Added HTTP rule graph, 24h/30m boundary, rejection and browser prompt-fill regression tests. Exact-head CI pending. No real production SQLite access, paid model invocation, independent manual acceptance or deployment.

## Repository governance candidate (2026-12-01, PR #13)

Legacy demo-wide reset and reset-pending HTTP routes now fail closed with 410 for authenticated authorized callers; no blanket rollback of completed task records or derived-task deletion is allowed through these paths. The isolated CLI reset utility and its historical research tests remain preserved. Generic assistant guidance distinguishes unstarted assignment changes from completed-report amendment. Current legacy request history, rejection/withdrawal and notifications are preserved; no approval path restored. New HTTP rejection/no-write and role checks are pending CI.

## Governance: historical prediction separation (PR #13)

Old prediction/model-evaluation HTTP routes are retired with explicit 410 after existing authentication and authorization; no model import, business-data writes or changes to amendment service, report history, clinical facts or derived-task logic. Core schedule/resource and current AI guide remain operational. New regression snapshots the isolated SQLite database before/after authorized and unauthorized retired requests. Candidate CI pending.


## 2026-12-03 — PR #16 continuation

No amendment authority or clinical correction policy changed. New manager placement/shift/stay previews use existing transaction and version protections; read-only previews do not trigger derived-cache refresh. Chat confirmation correlation is opaque metadata; original rejection codes, draft/role boundaries, adjudication and clinical facts remain. Intermediate amendment 46957055989 and agent 46957055929 successful; new source exact CI pending.


## 2026-12-03 — PR #16 distinct preview contracts

The new manager administrative action preview (`POST /api/agent/actions/{action_id}/preview`) is not an approval of a completed care report amendment. It uses the existing administrative writer within a rolled-back SAVEPOINT, verifies manager/session/draft scope, and returns a before/after projection and preview version; existing confirmation can optionally supply expected_preview. The ordinary direct employee report preview (`POST /api/schedule/tasks/{task_id}/report-preview`) verifies assigned ownership, uses the existing report writer in a rolled-back SAVEPOINT, and excludes photos and external storage effects; returned new task IDs are provisional. These do not replace employee amendment submission, manager amendment apply, clinical verification or history retention. Existing amendment routes and UI confirmation continue unchanged. No independent review or production data inspection is asserted.


## 2026-12-03 — Source-bound amendment content review at 59c82f3

Distinguish the existing amendment-impact preview from the new SQL-only report/admin previews. [report_amendment.preview](https://github.com/Yeargao/shelter_complete_ready/blob/59c82f3f9d9f05f47f21f2c746968fe89cdff73d/backend/report_amendment.py#L628) writes review metadata (awaiting_impact, reviewer/time/version/JSON and AMENDMENT_IMPACT_PREVIEWED when the version changes), but does not apply the proposed care/clinical/task correction. Thus earlier references to read-only amendment preview mean no effective care or clinical business mutation, not zero database writes. [submit](https://github.com/Yeargao/shelter_complete_ready/blob/59c82f3f9d9f05f47f21f2c746968fe89cdff73d/backend/report_amendment.py#L161) requires owned completed report, observed base version, valid result/reason, up to four validated photos, matching photo digests for duplicate pending requests. [apply](https://github.com/Yeargao/shelter_complete_ready/blob/59c82f3f9d9f05f47f21f2c746968fe89cdff73d/backend/report_amendment.py#L652) requires manager, active transaction, savepoint rollback, explicit confirm, reason, idempotency key, current impact version, 15-minute review age, fresh impact and exact allowed decisions. It never reopens the source task; independent clinical facts remain subject to actual approval/provenance checks. [Recovery route](https://github.com/Yeargao/shelter_complete_ready/blob/59c82f3f9d9f05f47f21f2c746968fe89cdff73d/backend/recovery_routes.py#L58) uses care_photos final-commit compensation for photo-bearing submission; no remote object deletion or ownership proof. Add this direct writer and its weekly tests to the amendment document dependency scope.

[Exact operational contract](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47088446419/job/144190692439) passed 151 tests in 31.880 s; three [rule_based](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47088446419/job/144190691834), [llm_first](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47088446419/job/144190692420) and [hybrid](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47088446419/job/144190692575) offline jobs each 189/189 (149 unchanged + 40 amendment), all safety assertions true; independent_blind_test false, real_gemini false, separate operational-amendment-v3-candidate. Not equivalent to independent evaluation or current production evidence. No business policy, source writer, corpus or authorization change.

### PR #16 N2 development-only delta review (2026-12-03)

The new asserted-event suggestion route in care_dialogue/chat_agent emits a candidate only after current task ownership and legal outcome checks; no automatic report, amendment submission, confirmation or approval is introduced. Added tests in test_chat_report_drafts.py cover this boundary and the offline diagnostic missing-value accounting. The amendment service, routes, clinical facts, transaction authority and frozen operational corpus are unchanged by ff2c637 and 81fd28d. [Amendment operational acceptance 47110647300](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47110647300) and [chat regression 47110647287](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47110647287) succeeded on 81fd28d. This is scoped delta evidence, not formal independent review.


## 2026-12-03 — P17 shared resource page scope

The new schedule selector and preview guards in ResourcePage affect the resource scheduler only. AmendmentReviews, its submission/impact/apply mutations, report evidence, review decisions, clinical provenance and original completed-task history are unchanged. The schedule preview/apply and amendment preview/apply remain separate contracts: no schedule setting authorizes a clinical or amendment write. Actual diff is limited to API scheduling types/options, ResourcePage scheduling controls and browser regression methods; no backend amendment or recovery route change. Earlier source b12e23068b6b786f5e418eb91178da409dd8a399 amendment operational acceptance 47130453071 and browser 47130453369 passed. New source 31d1b66063f12054e06efc368e43ffefc4f283da exact acceptance pending; no independent document review receipt claimed.


## 2026-12-03 — P17 resource-impact separation

P17-B/C/D adds a structured schedule card and deterministic manager resource projection, preview, save feedback and start validation. Existing report_amendment/recovery_routes, employee reporting and clinical proof writers, versioned review decisions and immutable original report history are unchanged. Completed tasks count toward effective capacity but are excluded from the actionable affected-task list; fixed/in-progress tasks remain visible, never automatically moved/unlocked. Scheduling settings are not clinical approvals. The new start check reuses existing placement_diagnostics; it does not redefine historical factual care reports or amendment permissions. Exact source 8d5886d1e8c598a4dc9c4f4659648f3f44b7ad73, amendment operational workflow 47141938159 and care 47141938109 succeeded; browser 47141938313 pending. No independent source-bound receipt or research acceptance claimed.
