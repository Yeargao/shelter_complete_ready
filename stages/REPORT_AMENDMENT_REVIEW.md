# 異常回報更正：第一階段候選（不可正式部署）

本分支只實作獨立申請、拒絕及非變更式影響預覽。舊功能尚未停用，前端和 Chatbot 尚未接入，正式套用目前僅限不改變回報結果及日期的備註更正；結果與醫療日期更正仍被阻擋。不要將本分支視為完成品或部署至正式環境。

## API（/api/schedule）

- GET /tasks/{task_id}/amendment-options：讀取有效回報及 care_workflow.allowed 的全部後端合法選項，透過 compatibility_only 區分標準與相容性代碼。員工只可查本人回報。
- POST /tasks/{task_id}/amendments：report_id、proposed_result、reason；base_version_id 必須與表單讀取的目前版本一致（首次更正為 null）；選填 proposed_note、proposed_date、evidence_reference。後者僅引用既有證據，不代表照片已上傳或核驗。
- GET /amendments：員工只可查看本人申請，管理者可查看全部。
- POST /amendments/{request_id}/reject：管理者必須提供原因。
- POST /amendments/{request_id}/preview：管理者同意進入等待影響確認；以既有 care_workflow、report-instance downstream、AND/OR policy 及 reversal fingerprint 建立預覽，不會改變任務或醫療資料。

- POST /amendments/{request_id}/apply：管理者提交 impact_version、逐項 decisions（備註更正只能 retain）、reason、idempotency_key、confirm=true。重新計算影響版本後才在同一 SQLite 交易寫入版本、正式備註投影及稽核紀錄；不變更任務狀態、依賴、臨床資料。

## 資料與安全

新增 weekly_report_amendments；原有表不刪除不重建。新表保留原回報識別、任務實例、入所期間、原結果、新結果、申請人、審核人、時間及預覽版本。部分唯一索引阻止同一原回報存在多筆開放申請。相同內容的重送回傳原開放申請。寫入由現有 SQLite BEGIN IMMEDIATE 管理。申請、拒絕、預覽事件寫入既有 append-only journal。預覽不是取消許可。

來源不明及跨入所期間顯示阻擋。未完成的正式套用交易必須整合正向規則、獨立醫療需求、年度疫苗、時間限制、取消／保留確認、臨床紀錄版本、快照與回滾，並驗證舊回報不再被直接收回。備註更正新增不可變 weekly_report_amendment_versions，透過受控投影更新 weekly_reports.note；原 weekly_report_instances 保留，後續申請讀取最近有效版本。歷史資料相容性及完整跨流程交易尚未驗收。

## 驗收

tests/test_weekly_schedule.py 增加真實 HTTP 測試：選項、角色、無效結果、冪等、重複申請、預覽、拒絕以及正式照護資料不變。初期 HTTP 測試遇到員工 POST 路由白名單缺漏，已修正。CI 46348219374 與 46348360759 照護回歸通過。新增 40 組申請／拒絕子案例及備註正式更正交易測試；後者尚待最新 CI 驗收。完整 14 任務／28 結果的更正組合、E2E、部署、Graphify、文件同步及 Chatbot 語料仍待完成。既有回歸不刪除。


## Full amendment continuation (2026-11-30)

PR #8 was already merged; the original feature branch is three commits behind main. Continue on `feature/report-amendment-review-full` from `663729fb69285f60f704f7e53988d0aafc2991fd` to preserve the newer main-only native deployment configuration and CI changes. Never merge or deploy this candidate without owner confirmation. Graphify source 433265acb4ca6c6f56be6eef44127845f7214090 is stale (verified by Compare); workflow-graph topic used as navigation only, then actual care_workflow, weekly_schedule, recovery_routes and report_amendment source reviewed. Current standard inventory: 14 formal tasks, 28 standard results plus six compatibility codes accepted by care.allowed. Counts are observations, not runtime constraints. Existing amendment choices omit these six codes; current submission also does not bind the employee's observed version. Both are targeted next. No claim of full withdrawal shutdown or result/date application.

Intake candidate: options now follows `care.allowed` and marks compatibility codes, preserving standard result titles; submission checks the observed `base_version_id` before accepting a new request. The existing matrix now enumerates every allowed original/proposed pair, including same-result note corrections, from the authoritative rules rather than fixed counts. The HTTP note-only test additionally checks stale form rejection and a second request against the current version. Test execution and independent documentation review are pending. No result/date application or direct withdrawal shutdown in this increment.


## Amendment intake remote evidence (2026-11-30)

Tested source `e87c648a44b6414830d62dcbf66e38763bfc5598`; Draft PR #11. Reversible care workflow regression run 46382630102, backend job 141725126737, completed success: 37 weekly, 15 report history, 27 care recovery, 98 recovery, 13 care dialogue, 19 chat workflows, 12 followups (221 total, no failures/skips reported). Dynamic allowed-pair matrix and stale-form/second-request HTTP tests passed. This does not verify result/date apply, withdrawal shutdown, UI or full amendment E2E. Document consistency run 46382630107 failed with `critical document requires review: care` (artifact 15359845607); Graphify run 46382630100 built fresh index for exact source (175 files) but failed its document audit (artifact 15358459429); extraction warning HealthPage.tsx. No review receipt or gate altered to hide failure. Other workflow snapshot: Vercel read-only gate 46382630060 success; natural-language baseline 46382630118 success; hybrid scenario 46382630046 success; semantic pilot 46382630193 success; chat agent 46382630076 success; responsive UX 46382630016, isolated browser 46382630127 and research validation 46382630176 still in progress at observation. Main verified unchanged `663729fb69285f60f704f7e53988d0aafc2991fd`; no merge/deploy requested. Local clone DNS failure; no screenshots of unimplemented UI. Pure evidence commit is not a new tested source.


## Amendment UI candidate (Draft PR #11)

Employee completed report cards now open the existing report dialog in amendment mode, with server-supplied options, current result/note, observed version, reason, optional date and evidence reference. Existing photos are displayed, not uploaded through this candidate. Manager resource page lists requests and permits preview/reject and explicit per-task retain confirmation for the supported note-only apply. Direct withdrawal buttons removed from these two pages; legacy API, Chatbot and clinical correction flows remain outstanding. Browser tests replace obsolete direct-withdrawal UI assertions with amendment cancel, approval and stale preview/reject assertions; existing backend legacy tests retained. No result/date approval, full dependency choices or full acceptance claimed. No changes to production deployment settings. Previous source completed 9/11 workflows; document and Graphify document audits failed. New exact SHA CI required.


## Result/clinical-date transaction candidate (PR #11)

Version-bound result application, effective observation overrides, explicit scoped task cancellation/retention and mandatory new target addition/reuse, with clinical-date delegation to the existing audited verified-fact service. Physical outcome changes with unresolved facts remain blocked; no procedure performed or records invented. Task cancellation retains rows and releases placements; old dependency edges archived in report events. Manager UI exposes allowed decisions. Tests add health result cancellation and re-add without reviving cancelled tasks; previous intake nonmutation assertions preserved. Exact source CI pending. Legacy withdrawal and Chatbot retirement still outstanding. No claim of full acceptance.
