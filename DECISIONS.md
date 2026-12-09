# 技術決策

- D-01。第一階段按工作項目合併各類結果與操作變體，共 15 家族。使用整組分派維持 94／38／57。
- D-02。以 Git 提交與 Actions Artifacts 保管可重建的里程碑。本機 checkpoint 保存提交、推送及 Run ID 當下的資訊，下一次合理提交一起保存。
- D-03。純追蹤文件允許 `[skip ci]`。PR 路徑篩選可能依累積差異判斷，因此不能只依新提交檔案類別推斷 workflow 會跳過。
- D-04。API 台帳以 Run／attempt 為索引，先保留額度再呼叫。尚未取得最終遙測的已保留額度不釋出。

- D-05。以 request-local ContextVar 收集模型預約後實際嘗試。路由與子查詢共用同一輪 trace；未回報 Token 的嘗試以 null 保存，provider modelVersion 與請求模型名稱分別記錄。

- D-06。任務圖用正式回報及任務關聯，依入所日期、狀態及角色過濾。聊天唯讀路徑不產生任務；員工日程等正式 API 原流程保留。指派診斷與正式 PATCH 共用同一套實際資格、技能、休息、時段及工時驗證。

- D-07。沿用需求群組 ID 建立八份獨立規格，以主計畫保存可取得要求、版本和依賴，以矩陣索引證據。

- D-07。2026-11-29 查 Gemini 3.1 Flash-Lite Standard 官價：每百萬文字輸入 USD 0.25、輸出含 thinking USD 1.50。保守估 3,000 輸入＋512 輸出、每輪最多一嘗試；一／二／三完整配對預留分別 1,332／2,664／3,996 次，USD 2.021976／4.043952／6.065928。三次超雙上限。無已對帳歷史時所有組皆禁止，真正估計上限由 Git 按受驗 SHA、Run、attempt 綁定預留，未花用或失聯額度不回收。https://ai.google.dev/gemini-api/docs/pricing#gemini-3.1-flash-lite

- D-08。付費 workflow 用中途只讀同步的指定分支 Git SHA 保存配置，驗證同一 ledger 每份既有 allocation 在後續 Git 文件均保留且內容相同，不接受歷史用量或來源重置。真實工作在普通 PR skipped，未知額度仍保持拒絕。

- D-09。Graphify 僅分析已提交白名單程式，固定上游 SHA；生成物以 source_sha 追蹤，不取代規格或 CI。新統計分開離線、Mock、real 層與標註、安全分母。不查看 v2 保留集逐案錯誤來調參；新開發回歸取自 R2 契約與程式檢查，不修改凍結資料及門檻。

- N-D01（2026-11-29）：新計畫以 main 945d5a3 為基礎建立獨立改善分支，不改寫已合併 PR #4/#5 的分支；歷史資料集、台帳及視覺門檻保留。第二階段驗收前不得修改第三階段前端。Graphify 需重新建立，不使用過期索引作為程式修改依據。

- N-D02：先修照護比較句路由，只有 server-authorized 候選可供模型選擇，嚴格 Schema、去識別化、一次工具呼叫、使用者明確選擇後才走既有草案／確認；保留原始權限、交易及前端。Registry 僅首項，非全面完成。
- N-D03：以 N-E03 最新六項 CI 為第一批後端驗收；原凍結189、門檻、台帳未變。新增 Mock abstain 支援，real-gemini skipped。既有 visual 排除聊天，故不宣告 N2 gate。第三階段及合併／新部署未開始。

- N-D04：Graphify freshness 以白名單 Git blob manifest 指紋核對，不因生成或純文件 commit 重建；dirty source 拒稱 fresh。bounded query 僅輸出小 Markdown；新增 module/topic 及 CSS source-location leads；此為靜態線索，必須核對原始碼。
- N-D05：各 improve/** 分支獨立 concurrency；main 只建 Artifact，不自動寫 main。publish 在遠端 source fingerprint 一致時以最新 tip 作父提交，正常 push；不覆蓋競爭提交。清除過時生成 Markdown、移除 repo 重複 HTML（Artifact 保留），保留 graph.json／歷史研究及預算。
- N-D06：唯讀日期 fallback 只選伺服器擷取的 literal candidates；Python 驗日期、連續範圍、查詢意圖與角色。單次語意工具後不再呼叫模型選查詢；非法日期或殘留敏感輸入拒絕。原查詢工具及其他 Gemini 功能不重寫。
- N-D07：300候選自建、51家族分割，未凍結；僅開發集 baseline，缺少 function/slot 觀測不得補猜。保留原 v2 及既有驗收。N2 未滿足，不進入 N3 或合併 main。


## Document synchronization increment
Decision: reuse bounded Graphify module leads; prior snapshots are explicitly labeled; strict final gate separate from draft checks.

- D-D05: retain four UNKNOWN groups and truncated/unmapped graph coverage as explicit review backlog. No receipts fabricated, no cleanup by absence of static edges, no stage gate bypass. Keep Draft PR #6.

- Pending review receipts are distinct from content certification; draft iteration can proceed only with a version-bound acknowledgement. Fresh audit reuses existing Graphify build. No new paid API or graph publisher.

- N2: unify actual service-branch selection and model allowlist in existing registry; no parallel business implementation; keep model suggestions separate from drafts and confirmation. Hypothetical interruptions preserve verified pending reports.


- D/N2 continuation: pending receipt binds source fingerprint and document blob, cannot certify CURRENT. Runtime contract comes from actual isolated FastAPI OpenAPI and registry, not inferred static docs. Registry is linked to server authorization and actual service evidence; model may propose only permitted candidates. Preserve existing care aliases, narrow new observation route to explicit 好轉; retain original date regression and add separate natural-language date case. Intermediate syntax/regression failures retained in N-E06; no gate weakened.

- N3 early start: explicit user instruction on 2026-11-29 overrides development order only. No claim of N2 acceptance. New UI comparisons use fixed N2 source; historical zero-difference test remains intact on fixed source, not relaxed for N2.

- N3-01: retain existing desktop drag, server validation, colors, workflow semantics and page geometry; make touch assignment and modal focus explicit. No production database or provider call.

- N3-02: preserve clinical palette and server logic; native animal exit modal, role-safe navigation and shared design tokens. Historical N2 exact-pixel replay uses fixed N2 source, not N3 candidate. N3 has independent evidence and rejects new outer overflow.

- N3-03: preserve business/API enums, explicit retry and confirmation, no paid calls. Axe pinned and diagnostic, new serious/critical rule types disallowed; full manual criteria still require actual evidence.

- N3: add 320px and login supplementary evidence; seed isolated visual caregiver fixture for nonempty task state, no changes to frozen research data. Preserve actual accessible-name assertion by role-based locator. Footer contrast fixed from measured baseline. N2 remains unverified.

- N3: use existing backend requirements for the N3 visual runner, not synthetic model metrics. Assert actual loaded evaluation state; bound numerical threads only in CI.


- N3 final acceptance decision: 10/10 CI and zero automated axe violations establish scoped evidence only; do not infer full WCAG AA from 586 incomplete observations or infer human usability from scripted trials. Preserve Draft PR and existing deployment; final document reviews and N2 remain open.

- Deployment gate: separate Vercel frontend input fingerprint from test/CI evidence fingerprint; normalize only git.deploymentEnabled, conservatively include unknown shared files, exact SHA release, all ten prior workflows, no Vercel requests on docs/tests/Graphify/backend-only. Default disabled until owner secrets configured; local rolling cap five/day, no automatic failure retries. No new production database or paid Gemini access.


- N3 residual target decision (2026-11-30): verified all 12 exact-source workflows succeeded and downloaded N3 metrics. Fix only quota link and resource pool skill checkbox, which account for 21 small-target observations across seven widths. Preserve fixed baseline, all existing tests, workflow logic, task palette and schedule geometry; add explicit per-width candidate-only checks. No unrelated dependency upgrades, main merge, real Gemini or deployment.


## 2026-12-03 — PR #16 continuation

Weekly objective conflict: existing regression requires maximizing assigned quarters before urgent coverage. Preserve coverage_first as default, introduce explicitly opt-in urgent_first and prove the counterexample in same fixture rather than modifying original test or inventing clinical policy. No live production priority switch. Local solver opt-in with strict primary quality certificate and global fallback; synthetic duration estimates not treated as measured labor. Manager previews additive/optional for compatibility, direct routes continue original validators. Independent owner clinical policy and all-ten acceptance outstanding.


## 2026-12-03 — PR #16 continuation: transaction, typed plans and paired evaluation

- Explicit bounded dependent manager correction is a draft only; actual write uses existing confirmation transaction. Clarification receipts use closed reason/slot/source tuples, not raw user text or candidate identities. Synthetic P90 reduces conflicts in selected traces but sacrifices coverage; no change to nominal durations or priority default. Local pair timing is runner/workload-specific, no global-optimality or performance guarantee. No review receipt, frozen evaluation, protected settings or release authority changed.

## PR #16 independent development checks, 2026-12-03

On request to continue independent tasks while blocked, develop and test them without advancing the formal acceptance sequence. Keep all core experiments local/offline, solver defaults intact, document receipts owner-controlled and the existing Graphify publisher gate active. A typed fan-out uses verified outputs from specified earlier steps; partial reads may be returned but a failed read prevents creation of a dependent correction draft.

An idempotent replay of an administrative correction returns the existing receipt before advancing dialogue state. A separate pending preview stays valid unless its own bound state changes.


- 2026-12-03 — Schedule session reservation: use existing ai_chat_sessions as the ownership authority; reserve authenticated fingerprint in the initial preview transaction before releasing lock for CP-SAT, preserve version and existing dialogue data, never persist bearer token. Recheck existing expiry with version/owner at publication and apply. No new table, automatic business write or policy change. This closes a source-confirmed cross-login session-clear invalidation path; new exact-head HTTP verification pending. Session reservation is plan-associated authorization metadata, not a completed task or care transaction.


- 2026-12-03 — T05 projection root: root incarnation is evidence, not an arbitrary identifier. Match against the already scoped current task map before exposing the edge; unknown root increments support uncertainty. This narrow read-side fix does not change shared mutation policy or claim that filtering a graph is a safe cancellation decision. Broader provenance checks in current_edges and dependency authorities remain independent work.


- 2026-12-03 — T07 database failure trace: SQLite errors escaping decorated endpoint handlers receive HTTP 500 with masked closed error metadata. Preserve unknown transaction outcome rather than infer rollback from exception; logs at this boundary omit exception message, SQL and object identifiers. Non-SQL unexpected exceptions retain previous propagation. No new write or retry policy.


- 2026-12-03 — T05 shared provenance: exact current instance matching verifies live task identity, animal and noncontradictory stay; preserve explicit report/edge binding semantics for previously observed NULL stay rather than fabricating a migration. Both group write and evaluation must reject any invalid active source and compare the existing task-level projection. Downstream uncertainty is not permission to cancel; scoped graph diagnostics remain read-only. Additional SQL lookups cached per graph read; no performance acceptance claim.


- 2026-12-03 — T03 local photo compensation: explicit caller-owned active transaction rollback proof before removing only operation-created local files with matching filesystem identity. Pass callback to existing two writers; no second business writer, no global storage cleanup, no remote deletion. Conservative retention for uncertain rollback/identity and outer commit/process crash; no claim of cross-resource atomicity. Document remaining S3 ownership/version and reconciliation requirements.


- 2026-12-03 — T08 clarification binding: use existing ai_task_versions tombstone CAS rather than a new revision store. Bind current task identity and version in server-owned menu state, reject previous unversioned state, validate under final draft transaction and strip internal reference from returned command. This changes stale menu behavior only; no UI or new confirmation authority.


## PR #16 T10 bounded expansion (2026-12-03)
- One resource-boundary expansion, max 32 added movable tasks and strictly less than all movable work, derived from unresolved tasks' legal candidate shifts. No transitive clinical movement, actual locks or state/policy changes. Use the same solver/certificate; retain global fallback and explicit budget remainder. Additional local solve capped at 3s and at most a third of an explicit budget (within the first two thirds of elapsed local allocation). This conservative candidate is not a complete disruption engine; no claim of global optimality. Exact CI pending.


- Fixed pending earliest date: enforce the existing placement hard rule in weekly solve for current/future pending locks, including artificial local boundaries; retain historical/completed/started semantics and require authorized repair rather than silent unlock. Expansion failure regression uses the previous genuine fixture with increased competing work and compares against the existing global solver under opt-in urgent-first. No new priority policy.


- T03 final commit compensation: explicit final commit only in photo-bearing report/amendment routes, inside the shared local compensation context; no additional writes after successful commit, outer connection scope remains intact. Real deferred FK commit failure test and injected lost acknowledgement test distinguish proven rollback from committed/unknown outcome. Remote deletion and crash reconciliation remain blocked by ownership/version and operational policy, not silently inferred from SQLite results.


- T06/T07 bounded diamond: allow only explicit numbered backward references with fixed join vocabulary inside the existing single-root grammar, require all verified identities equal the authorized root, and keep conservative all-reads guard for final draft. Expose local step numbers only in decision trace; do not infer dependencies from model text or unsupported candidate plans. No new business authorization or general DAG claim.


- T12 explicit event assertions require the selected start day's last applied event watermark and actual recorded event families, not inferred leave dates or hypothetical events. Retain all existing solver constraints and normal fallback; expose aggregate counts and explicit evidence limitation. Reject missing baseline/events, no automatic writes or expansion to arbitrary filtering. Existing non-assertive grammar preserved.

- Bind event evidence to the selected applied watermark in addition to normal revision, because weekly_applied metadata is outside the existing business fingerprint. Reject consumed event assertions even if another apply made no placement change.


- T05 unknown graph support: use left joins to retain incomplete active evidence for diagnostic counting, preserve strict verified-edge eligibility; known historical stay and exact verified void compensation excluded. Require actual task/instance animal identity for resource conflict projection; unknown count, no automatic repair or cancellation. No independent gold acceptance claim.


- T11 evidence quality: aggregate only from append-only observations; classify missing and contradictory evidence, never convert SQL-observed elapsed time or nominal slot to active labor. Real measurements and policy approval remain blocked; no automated buffer or production query.


- T02/T04 earliest transition: preserve delayed old placement, but reject start before earliest so it cannot freeze an invalid assignment; reuse the existing date comparison, not a new clinical reporting policy. Historical direct reports unchanged.


- T04 independent report journal replay: generate development-only mixed valid/invalid/fault sequences against literal state and event-count oracle, fresh isolated transaction fixture for each replay. Retain original and bounded reduced sequence on actual invariant failure; artificial reducer demonstration is not application failure evidence. No frozen evaluation changes.


- T07 trace distinguishes declared dependency failure from the stronger final correction all-prior guard; public reason enums/ordinals are non-authorizing. Failed read remains unknown; skipped handler only is no_business_write. No changes to operation or authorization policy.


- T10: keep primary fallback reason and add separate expansion skip reason/count; deterministic precedence empty, cap, full scope, budget. No changed threshold or release criteria.


- T02: explicit supplied dose date validation follows the pre-existing chat draft scope/future-date policy in the direct new report writer and preview. Stable rule IDs, no changes to missing-date clinical policy, prior idempotent replay, amendment, medical fact or defaults.


- T11: unsupported lifecycle event version and partial schema never authorize an observation classification; check monotonic recorded sequence/times and keep all SQL evidence ineligible for active labor. No migration or production access.


- T05: distinguish unresolved legacy-only support from absent dependencies, count coarse parent/root keys without reconstructing missing causal provenance. Preserve compensation and existing read-only role boundary.


- T07: copy only allowlisted rule evidence emitted by actual report confirmation 422, keep generic rejection transaction_result unknown rather than claiming rollback.


- T03: keep crash evidence and synchronous exception compensation separate; a file without a visible committed SQLite reference is not sufficient deletion proof. Real child-process fixture only, no runtime change or new cleanup API.


- T04: test reassignment and stay transition with real HTTP and literal expected state/ownership; reuse the production preview writer and isolated fixture, not a separate runtime service. No production data or authorization change.


- T09: observe actual solver phases on paired equal-budget workload without injecting status or requiring a machine-specific status. Preserve default coverage-first; compare actual selected schedules, not hypothetical optimality. Distinguish elapsed HTTP time, elapsed solver work and requested phase budget.


- T12: record actual daily shift date on the existing weekly event within the same writer transaction. Nullable additive migration, no backfill or new policy; aggregate source-backed date evidence is diagnostic, not a date filter or write authorization.


- T13: preserve the distinction between answer passage digest and observed bytes of the fixed current runtime source files. No arbitrary path lookup, external knowledge, Git-version inference or role expansion.


- T10: use real paired HTTP previews and literal occupied-quarter oracle at boundary cap 32/33. Preserve all locks, out-window state and original fallback policy, do not make nondeterministic elapsed time or full optimality a test expectation.


- T03: exercise current remote put boundary with synthetic provider and real SQL/HTTP; unresolved new objects preserved even after proven SQL rollback, actual provider ownership/version reconciliation remains open.


- T10: retain original literal fixture cardinality and boundary assertions; initialize authoritative synthetic vaccine/deworm data before the first population instead of loosening expected counts. No test removed or production behavior changed.


- T08: match only source-proven generated ID syntax in report subject, never query unauthorized rows to resolve it, and reject unresolved IDs as a whole. No note/date selectors or authorization expansion.


- T08 adapter compatibility: use existing care.RULES as the bounded label authority for minimal evaluation adapters without TASK_CATALOG; production uses its unchanged full catalog. Retain all previous assertions and actual failure evidence.


- T05: project active report identity only when the matching current task remains done; unknown on contradictory state. Retain attested vs verified clinical distinction and exact immutable origin observation. No new clinical policy.


- T02/T07: expose only stable IDs from existing actual admin writer 422 checks, with function-specific trace allowlist; no reason/status/authority change. T06: verify actual signed read to expiration race without changing the already implemented session contract.


- T02/T07: distinguish auth middleware rejection (no handler trace) from authenticated wrong-session rejection (masked handler trace). Do not modify production middleware to satisfy an incorrect test assumption. Require counted completed subtests before diagnostic success markers.


- T12: explicit affected date is a distinct opt-in event assertion; do not reinterpret old prompts or use missing dates as evidence. Date condition does not narrow solver constraints. Reject mixed urgent/date grammar until a distinct task-date source exists.


- T04: accept only actual linearizable HTTP outcome pairs and a literal DB state oracle. Preserve all prior assertions; no requirement on race winner frequency.


- Content review: add direct previously unmapped photo/duration sources to existing managed authority groups; no change to any existing source pattern, immutable/protected/historical rules or approval mechanism. Distinguish metadata writes in amendment preview from no effective care write. Keep historical statements explicitly historical; exact CI not independent certification. No receipt write or scope waiver.


- V7: display aliases from audited Austin CSV prefer dog names, supplement with cat/kitten names solely as aliases (not individual identity or medical record). Explicit opt-in fresh isolated seed only; preserve source rows/photos and existing databases. Shared deterministic lexical evidence boosts existing CLIP scores, exact byte match priority, manual confirmation and gallery CAS retained. Optimistic placements never overwrite the query snapshot; preview/write failure differentiated, server validation unchanged, no retry for uncertain write. Use existing improve/** branch Graphify publication; no workflow weakening.


- V7 runtime contract: optional manager review notes apply to reject/apply only; do not weaken applicant reason, explicit approval, CAS, idempotency, permissions or frozen research criteria. Synchronize registered runtime requirements and managed API prose instead of suppressing validator.


- V7 clinical approval: optional manager remark is not the clinical justification. When explicitly approving a verified clinical change without extra remark, use the already-required applicant reason with the provenance prefix `依申請原因核准：`, keep review_reason empty, and continue requiring evidence/verification/manager confirmation/CAS/idempotency. Standalone clinical APIs retain mandatory reason. Visual tests track intentional removal of duplicate free-text criteria UI; preserve frozen model/API tests and exact login comparisons.

- CDX-01。以 Gemini 後端既有金鑰、配置模型、隱私允許及本地配額作為服務啟用條件。保留一次傳輸與既有冷卻限制，設定錯誤交由管理者核對。
- CDX-02。模型只回傳受限觀察分類，服務端依實際指派驗證任務。原始觀察文字可隨草案核對，臨床結果由照護人員選擇後經既有確認流程提交。
- CDX-05。由任務池承擔垂直捲動。保留每組四張、兩欄及 128px 最小列高，長內容可增高。
