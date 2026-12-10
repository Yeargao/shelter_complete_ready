# N2 — Hybrid Agent 語意解析架構（實作與待完成契約）

## 異常回報離線語意（2026-11-30）

chat_amendment.py 與 chat_agent.py 使用同一明確槽位解析、姓名／任務及日期範圍、相對日期換算、結果／原因／日期／佐證／備註收集、本人查詢、版本與會話確認。失敗改成功需補問醫療日期與佐證；提交只建立待審申請，Python 管理者服務唯一批准交易。修正「我的」查詢不當成姓名；89 草案回歸在 6e75fe 通過。任意未覆蓋自由語句保守澄清，不冒稱全 NLU 或獨立盲測完成。使用者允許不強求 Gemini；保留 Mock／離線驗收。


2026-11-29；本文件不是全功能驗收證明。基線 main 945d5a3b35774aa838f5cf11b941126c80eaa969，Draft PR #6。

## 已實作：照護比較句
- 根因：chat_agent.py 的 `not cd.UNCERTAIN.search(phrase)` 排除含局部不確定詞的照護描述；shelter_chat.py 的 ask_single 在讀取意圖／Gemini 之前呼叫 chat_intent.dates，未分辨比較日期與查詢範圍。
- chat_semantic.py 的 local_comparison 僅辨識高精度改善＋未康復的斷言家族；現況不確定、否定改善、假設等不強制解讀為改善。未知且符合目前受限照護路由者才嘗試 model_selection。不是一般自然語言的完整文法。
- Schema: SemanticSelection（八類 intent、function、candidate、current_outcome_uncertain、missing_slots、uncertain_slots、time_roles）。時間 clue 必須在已去識別化原句中存在。拒絕額外鍵、非整數候選、越界候選、不合法角色、意圖不一致、缺少／不確定的關鍵欄位。abstain 不得選候選。
- Python 從資料庫取出今日本人可回報任務、使用 drafts.task、care.allowed 和規則合法結果建立候選；模型只能回傳候選序號。回傳的是建議，不建立正式回報，也不替使用者建立草案或確認。原本 canonical report 指令仍走正式驗證及確認機制。
- 模型輸入只含最少去識別化文字和任務／結果類別，不含 DB ID、姓名、Session、SQL。safe_text 目前拒絕殘留英文數字及可能敏感詞，限制部分合法日期、錯字等輸入，尚需擴充成更精細的遮罩與候選代號。
- 共用 llm_service.generate_tool、預算及 telemetry；受限路由每次一個 semantic model call，無後續模型業務執行。tests/run_mock_chatbot_experiment.py 支援新工具的 abstain 回覆；不可將 Mock 當作真模型表現。

## Function Registry（歷史最初版本，現行定義見下方）
| 功能 | 狀態 | 意圖、條件、角色 | 槽位 | 寫入／確認 | 服務 |
|---|---|---|---|---|---|
| report_care_task | 已登錄，受限候選 | REPORT；caregiver；本人今日合法任務、結果合法 | candidate 必填；time_roles、uncertain_slots 選填 | 正式功能會寫入；必須確認；解析僅建議 | chat_drafts.prepare/confirm |
| abstain | Schema 保留控制值，非業務功能 | 任意未解決意圖 | candidate=null | 否／否 | 原有安全澄清 |

下一步：盤點既有 chat_agent、chat_intent、shelter_chat、care_workflows、chat_drafts、正式 API 的 QUERY/GUIDE/HYPOTHETICAL/WITHDRAW/CORRECT/CANCEL_DRAFT 等所有合法功能，登錄實際服務、角色、所需參數與安全性，不新增重複業務實作。未完成前不可宣告統一 Function Registry。必須擴充 query temporal fallback：日期錯誤不能在可安全解析時直接阻擋 Gemini；只允許原句可核驗的時間線索，Python 換算並拒絕非法日期／區間；不可用預設今天掩蓋錯誤。多意圖須辨識關係，任何寫入需獨立確認，假設與詢問不轉成寫入。支援真正缺槽位、entity 歧義、DST/FSM 上下文、話題暫停／返回及取消；不信任模型授權、時間、ID 或 confidence。所有正式交易、CAS、角色、入所期間、指派、衍生及逆向維持既有服務。直接唯讀聊天的摘要模型用途仍需評估，保留其他 Gemini 功能與測試。

## 新自然語言資料集規格（待建立／凍結）
原 v2 189 及 protocol hash 必須保留。新增最少 300 筆以真實使用情境獨立撰寫，不只改寫固定指令。分類配額：口語50、複合30、否定30、局部不確定30、日期30、省略及代名詞30、多輪切換30、隱含操作30、錯字及不完整20、跨角色20。每案記錄 id、family_id、category、role、初始業務 fixture、turns、每輪預期 intent/function/slots/missing_slots/time_roles、entity resolution、預期 DB 狀態、draft/write 許可、後續流程、安全條件。按語意家族整組分派 development/validation/held-out；凍結 hash、審查近似重複與來源；不依保留集錯誤調整程式。不冒稱外部盲測。不以目前五個新增回歸測試替代 300 個獨立案例。

## 驗收門檻
原 189、額外300、Agent regression、交易、DST、多輪、HTTP、Playwright、Migration、budget 及 fallback；保留逐像素與 DOM 幾何比較，另加聊天本身視覺驗收，不能遮掉聊天後稱全站已驗。分別統計 intent accuracy/macro-F1、function accuracy、slot F1、entity resolution accuracy、joint goal accuracy、temporal accuracy、task success、clarification accuracy、unnecessary clarification、unsafe rate、本地比例、Gemini 比例、呼叫量、Token、cost、P50/P95，標明分母及缺失。區分離線／Mock／real；B-03 未對帳時 real-gemini 禁用，不能重置預算。未滿足 N2 必要門檻不開始 N3。

## 接續實作：唯讀時間語意與候選資料集
- chat_semantic.py 新增 query_shelter registry entry／QueryTimeSelection／IndexedTimeRole；shelter_chat.py 在本地日期解析失敗後，僅合法 QUERY 進入 interpret_query_time，選擇已驗證原句 literal time candidates。Python 換算、驗證順序與 31 天範圍；非連續日期不合併，比較/觀察/計畫要求澄清；非法日期不呼叫模型。成功解析直接使用原本查詢計畫及權限，不第二次選意圖。新4 regression、Mock compatibility、79 tests 與六既有 CI 通過。不是完整 temporal parser，仍有無法抽取線索及非 QUERY 語句限制；registry 僅兩個已接入結構化語意功能。
- 新300候選及 schema validator：tests/scenarios/natural_language_v1_candidate.json、tests/natural_language_corpus.py；開發集真實 HTTP evaluator tests/run_natural_language_candidate.py，專用 GitHub Actions。180/60/60 group split，51 family，未凍結。開發集180筆全執行，intent 129/235、Macro-F1 .5970，case 71/180，function 33/60 observable；其他指標缺失，見 N-E05。不足以宣告 N2 完成。下一步只基於 development 及新獨立開發例改善；validation/held_out 等 review/freeze 後按固定協定評估。

## 2026-11-29 接續：N2 Registry 與多輪回報

- 現行權威來源為 [chat_semantic.py](../backend/chat_semantic.py) 的 `FUNCTIONS`。新增 guide_care_workflow、explain_hypothetical、withdraw_report_guidance、preview_report_reversal、correct_animal_record、cancel_draft，加上原兩項共八個高階聊天能力。每個項目有角色、服務、條件、型別、測試與模型曝露範圍；只有兩項目前支援既有 Gemini 結構化 schema，其他不允許模型自行執行。完整業務 API／工具盤點及 general multi-intent 尚未完成。
- Registry 角色與模型 schema 驗證接至既有語意驗證器、實際回報／更正草案、取消及逆向預覽分支；回傳 function/function_stage 只在實際 service branch 記錄，不當作完成交易。查詢及教學也記錄實際分支。保留原 CAS、權限、業務服務、確認與正式資料保護。
- 對已驗證 pending task 的自然結果短句，先用 Python 的明確結果槽位解析；不確定、假設或問句不得自動轉成回報。未辨識的明確結果槽位可使用一次既有結構化模型呼叫、僅提出合法候選，尚未建立草案。假設性插入可保留原回報狀態；口語取消、自然日期回答與局部唯讀口語 alias 補強。不是全領域語意理解完成。
- 實作與新增回歸測試送遠端 CI；未使用付費 Gemini、未調整凍結資料及保留集，未修改 frontend。完整內容審查仍 pending，禁止標記 CURRENT 或開始 N3。

- 高精度照護句補強：明確「有好轉」與「未康復」雙斷言不要求比較日期；保留否定、假設、不確定的拒絕邊界。僅依既有指派與合法結果提供回報候選，無草案或業務寫入。保留原本日期槽位回歸，口語日期另立案例。

- 既有「略有改善／尚未痊癒」回報別名保留原路徑；新規則只補明確「有好轉」雙斷言，避免截斷既有新手操作流程。驗收須同時核對舊回歸與新案例。

N3 early-start is explicitly user authorized. The N2 semantic contract and historical zero-difference evidence remain incomplete/independent; the following frontend interaction changes belong to N3, not N2 acceptance. See [N3 UX](N3_UX.md).

N3-02 intentionally changes the shell and animal UI. Historical N2 non-chatbot zero-pixel workflow now replays fixed source 2e70a6f, not changed N3 source. N3 current source is captured separately. This does not satisfy missing N2 chatbot-specific acceptance.

N3-03 chat presentation and interaction changes do not change Python semantic routing or transaction services; historical N2 visual source remains fixed. Current N3 overlay screenshots and actual confirmation regressions are separate evidence.

N3 follow-up avoids retrying an already received chat response if subsequent status synchronization fails; no changes to model or server behavior.

N3 test fixture is an isolated visual/interaction fixture; it does not replace or mutate the N2 frozen dataset.

## V9 Registry 補充（候選）

目前 11 個高階能力；新增 `list_correction_requests`、`query_reversal_capability`、`verify_legacy_recovery` 均為唯讀，最後一項僅管理者可用，三者不曝露予模型 schema；既有兩個模型 schema 不變。審核提示同時顯示員工禁止自行收回與須管理者審核。非物理觀察的完成收回保留可信事實、誤報更正重播；實體照護兩者均須保護。完整 N2 驗收仍未完成。


## 異常回報 UI 候選（PR #11）

本次員工與管理者工作台已改用異常回報 API。現行 Chatbot Function Registry、逆向預覽與自然語言舊流程仍未遷移，不宣稱 N2 或全面停用收回已完成。舊版凍結研究資料與門檻不修改；新瀏覽器測試獨立驗證異常申請、審核及過期預覽保護。


## PR #11 current offline amendment routing

`backend/chat_amendment.py` resolves only owned completed tasks by ID, animal/task label and date; ambiguous matches require selection, missing result/reason require clarification. Version observed by employee and confirmation bound to same session; submit uses shared service. Legacy withdrawal public routes deny. 88 draft tests passed; new 189-case three-mode offline acceptance passed. This is bounded deterministic NLU, not completion of general N2 or paid model validation.


## Offline clinical correction dialogue extension

The bounded collector distinguishes original report date from explicit proposed clinical date, accepts date/evidence/note slots, resolves relative dates before confirmation, and binds the exact date/evidence to the observed report version and session. A failed vaccine/deworm outcome proposed as successful prompts for the missing clinical date and evidence; no business data changes on chat submission. Read-only animal-name status filtering is scoped before rendering localized statuses. Tests cover modified confirmation, pending requests, other-owner exclusion and no medical writes. No Gemini required; unrestricted free-form interpretation remains outside the tested contract.


## N3 residual target-only change

The new CSS affects only the dashboard quota link and resource pool skill checkbox. It is explicitly N3 UI work, not a new semantic or N2 zero-difference claim. Historical pinned N2 comparison remains unchanged; source d84310d passed historical visual and current operational checks. Independent semantic/strict review remains pending.

## PR #12 local injury guidance and optional note follow-up

Injury observation phrases such as 扭傷、拉傷、擦傷 are interpreted by a bounded local rule, with scoped task candidates for the assigned employee and no direct report creation. Negation/uncertainty are not completion evidence. Explicit report result can produce a confirmation draft with an empty note. A note-only follow-up uses the authenticated session's live pending draft, validates the exact prior task/version/result/date inside the write transaction, invalidates the previous confirmation ID and issues a replacement; cancellation and stale/unauthorized tasks remain blocked. This is not evidence of unrestricted implicit NLU or a real Gemini evaluation.

## PR #12 rule-derived guide and remaining operational acceptance (2026-12-01)

The four care graphs are generated from backend RULES/GROUPS/next_task, with explicit annual vaccine, sterilization provenance and readmission edges; task color authority is shared with the schedule. A read-only authenticated guide route exposes public workflow and role/confirmation metadata from the registry. Chat suggestions and common prompt examples only populate the composer; explicit send and existing server confirmation remain required. Injury observations support scoped explicit pronoun references and additional injury vocabulary; candidate task selection is limited to today's owned legal tasks. Affected-assignment notifications reuse the existing outbox and shared query in the bell; no new write authority or offline push. Added HTTP rule graph, 24h/30m boundary, rejection and browser prompt-fill regression tests. Exact-head CI pending. No real production SQLite access, paid model invocation, independent manual acceptance or deployment.

## Repository governance candidate (2026-12-01, PR #13)

Removed unused legacy frontend request wrappers, reversal-preview sessionStorage handoff and generic guidance that suggested manager withdrawal. Current user-facing correction guidance uses the existing amendment review process; no new Function Registry capability, model exposure, query scope or transaction authorization is introduced. Retained historical correction read/reject/withdraw and notification paths. Added targeted direct-guide and retired-demo-route HTTP regressions; exact-head CI and independent N2 acceptance pending.

## Historical model retirement boundary (PR #13)

The old Stage 2 structured statistical answer and model metrics endpoints are retired (410 for authorized callers; existing RBAC remains). They are not Hybrid Agent functions. The active local rules, Gemini schema, Function Registry, report drafts, care guidance, AI evaluation and frozen research contracts are unchanged. Prior model tests remain offline; new cold-start and retired endpoint regressions pending.

The first retirement CI exposed an obsolete JSX-only assertion (`t.report?<div>`). The present completed-report branch has a dedicated class and two explicit controls. Keep the completed-task condition and strengthen the static check to require both view-report and amendment handlers plus the actual amendment API call. No business implementation or test threshold changed; retest pending.

## Governance — frontend dependency cleanup

Audit of all 57 tracked frontend source/style/config/test paths and 12 workflow files found no current references to recharts, clsx, tailwind-merge or @radix-ui/react-slot. Lucide remains in the dashboard, notifications and chat UI. Remove four root dependencies and only unreachable lock records (40); retained versions and integrity metadata unchanged. CI npm ci and npm lock-only reconciliation must validate the result; no registry/function, semantic, role or backend transaction changes. Independent N2 review remains pending.

The actual npm reconciliation on 6a60af3 passed npm ci, then produced two metadata-only differences: csstype devOptional=true and object-assign dev=true. Adopt exactly that npm-generated diff without changing versions/integrities; rerun the unchanged lock reconciliation and build. No Agent behavior changes.


## 2026-12-01 — PR #14 production release scope

Fixed one generic staff undo fallback that still recommended the retired withdrawal UI; it now directs users to amendment review. Added regression for completed reports and no report/task mutation; no new function, permission or model call. N2/N3 research acceptance remains pending.


## 2026-12-03 — PR #16 continuation

Bounded compound candidates (max six) report classified intent/dependency, not actual permission. Conditional uncertainty and unsupported dependent steps fail closed; existing registered service/DST/confirmation routes still own execution. Subject-only report resolution excludes note/result text; task ambiguity/unresolved clarification includes explicit reason metadata. Server-side task menus and outcome slots bind the exact task version, animal, label and day; old unversioned slots fail closed. Selection and final draft writer revalidate the binding, including task-ID reuse and reassignment ABA. Internal version references are not returned in the draft command. Decision trace remains request-local with unknown fields rather than invented evidence. Confirmation response includes opaque hashed server draft/action receipt reference, transaction status; rejected original HTTPException is re-raised with X-Decision-Trace metadata and no reference. An escaping SQLite error produces generic HTTP 500 and an error trace with transaction_result unknown and no receipt; only trace ID, registered function and exception class are logged by this boundary. An exception alone is not proof of rollback; reconcile state before retry when commit outcome is uncertain. No real Gemini call or new write tool. Independent paired clarification, typed dependency execution, trace coverage and N2 final review pending.


## PR #16 — bounded typed read dependencies

Two explicit steps (`查詢動物 #ID 資料；根據上一步查詢牠的疫苗紀錄`) use the registered read function twice. The first step's actual fresh signed context and factual source must match the requested intent and server-resolved animal ID; only then may the second step consume the authorized animal output. Both calls reapply existing role restrictions. The exact grammar uses local routing even in llm_first mode; no new model function, write authority, draft or persisted plan. Unverified output stops dependent reads, and expected/current session version is checked. All other unsupported dependent compound operations retain the conservative rejection. Read-only plan does not mutate session context; this is not a general DAG executor. Tests pending on latest commit.


## 2026-12-03 — PR #16 natural-language schedule and shelter knowledge

O-E/H-E share the existing Function Registry and operation-event safety checks. Explicit local-only functions preview_dynamic_schedule (manager, preview only) and query_shelter_knowledge (role-scoped read) are not model tool exposure. Unknown syntax, forbidden injection and uncertain compound intent fail closed. Neither extension advances medical/report intent or executes a medical write; a pending amendment confirmation must be handled first. Session version is checked before and after extension execution. The scheduler uses a 6-second solver budget, rolling seven days and today through +30 days; existing coverage-first default retained, local strategy may fall back to global, urgent-first is opt-in. Actual current guide/rule output supplies sources and SHA256 receipt; it is not a general vector RAG, historical document search or medical diagnosis. Telemetry distinguishes plan_metadata_only from no_business_write. O-E/H-E independent evaluation and full acceptance pending.


## 2026-12-03 — PR #16 typed-plan continuation and preview boundary

The earlier two-step read-only example is historical. Current `chat_intent.typed_read_plan` accepts 2–6 explicitly typed linear steps: first an explicit animal ID and a supported read field, then same-animal dependent reads of health/data, vaccination, deworming or care reports. Only the final step may propose a manager-only explicit health registration correction (`健康`, `生病`, `受傷`, `未確認`); it prepares the existing administrative confirmation draft, not a medical fact or completed operation. `chat_agent.run_typed_read_plan` validates each actual database answer and signed context (intent and animal ID), rechecks session/auth/version, original animal snapshot and pending-draft absence in the draft-creation transaction, and stops unverifiable dependent steps. Other dependent syntax is conservatively rejected. No general DAG or automatic confirmation. The administrative action preview reuses the SQL-only writer in a rolled-back SAVEPOINT; an optional expected_preview binds confirmation to the preview, preserving the existing legacy confirmation path. Current extension schedule previews bind auth/session/version and expire after 15 minutes; chat cannot apply the plan. The existing session row reserves the authenticated owner before solving, without advancing dialogue version; plan_metadata_only includes this authorization reservation. Publication and apply recheck any existing session expiry. A different login cannot claim an already reserved session through clear. A rejected or no-source knowledge query has no content digest. This describes implementation scope, not formal independent acceptance.

## PR #16 independent development checks, 2026-12-03

The 2–6 step typed animal query accepts an explicit earlier step (第1步 through 第5步 when earlier) or 上一步. Each dependency consumes only that numbered step's locally verified signed read result within the same authenticated request. Independent read branches may continue after a sibling read fails. A final correction draft requires all preceding reads to succeed and the existing manager, session, version and snapshot checks. Invalid forward or self references prompt clarification. Schedule previews also accept 後天; rejected modifier combinations return a bounded schedule_options clarification. Knowledge lookup admits only the two authenticated application roles.

An authenticated retry of an already applied administrative correction returns the idempotent receipt and preserves the session version used by other pending previews.


### 2026-12-03 — Typed multi-parent diamond candidate

An explicit numbered reference may join multiple earlier steps with `與`, `及`, or `和`, e.g. `根據第2步與第3步查詢牠的健康狀況`. All declared parents must have verified signed database outputs for the same authorized root animal; duplicates, self/forward/out-of-range references are rejected. Independent branches may continue after a failed parent; a final manager correction still requires all preceding reads to succeed plus existing draft, role, session, snapshot and confirmation contracts. Decision traces include bounded `depends_on_steps` derived from actual typed steps (null outside this contract), never entity/action IDs. No arbitrary function selection, cross-entity join, parallel execution or automatic business write. Exact development CI pending; independent family evaluation remains required.


### 2026-12-03 — Explicit event-asserted scheduling candidate

The manager-only grammar `依照上次套用後已登錄的請假與班表更新及新緊急任務重新排程 今天 局部 緊急優先` combines a closed list of recorded event families, start date, solver scope and priority. Each event must be present after the actual selected window's applied event ID in the captured preview transaction. Missing baseline/events return 409, invalid grammar clarifies. This checks historical event presence, not date-specific affected staff or exclusivity; the existing solver still handles all current constraints/events. Counts and scope are reported without raw IDs. No unrecorded events or automatic shift/placement writes, existing session/auth/expiry/revision and manual apply unchanged. Exact CI pending; independent semantic/event evaluation remains required.

The event-asserted plan binds the exact selected applied event watermark at publication and confirmation; a competing no-change apply that advances only this metadata invalidates the assertion even when the ordinary business revision is unchanged.


## 2026-12-03 — Source-bound content review at 59c82f3

The registry at this source contains 14 named high-level capabilities; only report_care_task and query_shelter have model schemas. Earlier counts and pending entries above describe historical increments. Existing deterministic reporting checks every recognized generated ID (UUID, carry/followup, readmit, health-event and catalog-derived IDs) against the current owner's eligible tasks. Result/note text is excluded as a selector. Unknown or mixed unauthorized IDs are rejected as a whole. The handler's 422 decision trace copies only function-specific closed rule IDs; the four administrative correction IDs cover field set/value, deworm date scope and future vaccine date. Staff denied at authentication middleware have no handler receipt. Wrong-session handler errors are masked, no receipt reference; an exception does not itself prove rollback. Typed dependent reads reject publication after session expiry, including the final proposed correction. Found knowledge receipts include observed allowlisted runtime source-file hashes, not a historical Git version or approval of an external SOP.

For an explicit date-qualified event assertion, use the same bounded grammar with `班表日期：明天` between the leave/shift event list and `重新排程 今天`. The affected day and rolling start are independent. Unknown/other-day records cannot satisfy the date assertion; urgent-task/date combinations are rejected. Existing unqualified grammar remains event-presence only. The solver still uses all current constraints; late publication rechecks revision, apply requires the existing manager confirmation. Neither grammar performs an automatic business write.

Exact source evidence: [Chat backend](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47088446372/job/144190691742) 122 draft tests in 14.106 s, 13 ID rejections, five validator cases/four rule IDs, two expiry races with no drafts. [Development candidate](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47088446420/job/144190692540) executed 180 cases: per-turn intent 139/235, macro-F1 0.632069, case intent exact 81/180; function matched 41/72 observable (180 total), unsafe 0/180. These are scoped development observations, not complete task success or independent holdout; N2 remains IN_PROGRESS. [Semantic pilot](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47088446418/job/144190691301) explicitly reports missing_key, real Gemini disabled, call reduction null. [Care exact-date test](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47086838178/job/144185061088) passed at 1c4413d. Actual sources: [registry](https://github.com/Yeargao/shelter_complete_ready/blob/59c82f3f9d9f05f47f21f2c746968fe89cdff73d/backend/chat_semantic.py#L33), [selector](https://github.com/Yeargao/shelter_complete_ready/blob/59c82f3f9d9f05f47f21f2c746968fe89cdff73d/backend/chat_agent.py#L1135), [telemetry](https://github.com/Yeargao/shelter_complete_ready/blob/59c82f3f9d9f05f47f21f2c746968fe89cdff73d/backend/chat_telemetry.py#L51), [grammar](https://github.com/Yeargao/shelter_complete_ready/blob/59c82f3f9d9f05f47f21f2c746968fe89cdff73d/backend/chat_extensions.py#L22), [schedule](https://github.com/Yeargao/shelter_complete_ready/blob/59c82f3f9d9f05f47f21f2c746968fe89cdff73d/backend/weekly_schedule.py#L1134). This review corrects documented scope and evidence, not an independent final approval.


## T13 source-informed transition development coverage

Added a pending isolated HTTP regression in tests/test_chat_report_drafts.py for the 28 public care result branches with exact literal expected transitions, citations and passage hashes across manager and caregiver, plus wrong-result and appended-action abstention. This does not expand the bounded knowledge grammar, runtime sources or write authority. Exact CI evidence pending; not independent labels, broad relevance evaluation, external SOP or N2 acceptance.


## T13 exact conditional-query normalization

The 24eab35 draft HTTP test found an NFKC slash mismatch for 健康問題追蹤狀況未改善／惡化. Reuse the existing chat_intent.normalize for exact conditional query matching, preserving canonical result labels and citations in the response, no new write or role scope. All 28 public outcomes remain in the oracle; full/half-width variants and abstentions require new exact CI. No independent N2 acceptance.

## 2026-12-03 — development evidence and current-event assertion candidate

Exact pre-change development run [47104854075](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47104854075) at ad628644: 180/180 cases executed, 81/180 case intent exact, 139/235 per-turn intent, macro F1 0.632069, 41/72 observable function matches (180 cases), zero observed unsafe cases. Of 99 mismatched cases, implicit 20, topic switch 15, colloquial 14, uncertainty 13, temporal 9, compound 7, negation 6, typo/incomplete 6, cross-role 5, pronoun 4. The exact development artifact records 44 REPORT→UNCERTAIN and 14 REPORT→QUERY labeled turns. The new explicit-event grammar distinguishes asserted current illness, vaccine administration and deworming outcomes from bounded future scheduling uncertainty. It only suggests currently assigned authorized tasks with legal results; no new automatic draft or write, no model schema or role changes. Existing exact outcome grammar remains the primary legacy path. Unknown statements still fail closed; independent evaluation pending.

The development runner now retains structured evidence from actual report/admin drafts, signed read contexts, typed suggestions and closed decision metadata. It separately reports per-family and per-label confusion, sparse case-level annotated parameter comparison with match/mismatch/unobserved denominators, value-F1 diagnostic, joint annotated match, entity/temporal diagnostics, explicit function coverage, observable clarification reasons and model usage. Missing information is not filled using expected labels; denial cases are not counted as successful entity resolution. These are development diagnostics, not formal per-turn Slot F1/JGA, unnecessary clarification, full task success or independent held-out metrics. The original metrics and execution/safety gate remain unchanged. No candidate or frozen corpus edits, no validation/held-out evaluation or paid calls. New exact CI and content review pending.

### Exact development evidence (2026-12-03)

Source 81fd28da25a1bdf34ecdc16ba158697fc89415f9, [offline development run 47110647175](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47110647175): 180/180 executed, 94 exact-intent cases, 152/235 correct intent turns, macro-F1 0.6512626937, 54/83 observed function matches, zero observed unsafe cases and execution errors. Candidate SHA-256 a186aa910851a84e7b6a152d2c335f1906af50f073f4024b81467e406e5cb6c2 unchanged. Case-level parameter diagnostics: 89 matches, 5 mismatches, 246 unobserved of 340 annotated values; 36/170 all-annotated cases exact, 41/170 fully observed; entity 34/120 observed and matched; temporal 14/16 observed matches out of 50 annotated; clarification reason 0/30 observable. Zero model calls. These are development diagnostics, not formal per-turn slot F1, JGA, task success or independent blind acceptance. Keep those metrics null until supported. No held-out tuning or production writes; 86 development cases still fail exact intent.


## 2026-12-03 — P17 deterministic GUI boundary

The manager ResourcePage can now request the existing schedule preview API directly with rolling=true, strategy=global/local and priority_policy=coverage_first/urgent_first. GUI default remains global/coverage_first, whereas the PR16 bounded Chatbot grammar uses its existing local default and six-second solver budget. The GUI does not invoke the semantic parser, Function Registry, model, or internal event assertion grammar. The frontend records GUI date/strategy/policy with its preview; actual scope comes from rescheduling.scope rather than the selected option. Chat handoff still uses existing resource-day/resource-plans storage, its authenticated session/expiry and scoped cancel endpoint. Existing apply route retains the server's role, revision, plan status and transactional placement checks. Ordinary GUI plans have no new time-based expiry contract; stale plans fail the existing revision check. A GUI apply failure requires a fresh preview. No N2 research or model acceptance changes. Source 31d1b66063f12054e06efc368e43ffefc4f283da; exact new CI pending. The earlier b12e23068b6b786f5e418eb91178da409dd8a399 browser run 47130453369 passed 36 tests including real GUI local preview and unchanged fixture assignment on cancellation. This is not evidence of a complete independent semantic review.


## 2026-12-03 — P17-B/D supplemental typed presentation and deterministic shared read

User-supplied P17_Chatbot_Resource_Impact_Addendum.md (SHA256 cdee756096e4f5bce8ae8fe52374176f86d2862a0c854572f1550873b27d49f9) extends PR17, not N2 research. The existing backend schedule preview now returns requested strategy and actual seven-day dates as typed fields alongside diagnostics/quality; the semantic parser, Function Registry and solver policy are unchanged. The schedule card displays requested versus actual scope, counts and explicit FEASIBLE/OPTIMAL wording; fallback codes have Chinese explanations, full original answer and technical source details remain expandable. Plain answers remain text, never interpreted as HTML or executable URLs. The card uses the existing controlled ResourcePage handoff and scoped cancel endpoint; same-login/tab observed server success from ResourcePage updates the saved/cancelled card; 409 marks stale and unconfirmed network/absent-plan cancellation marks unknown, rather than claiming success. Old/cross-tab/expired status may be only last-known; inspect current resources, no automatic reapply. The manager's chat conflict panel reads the same authenticated deterministic GET /api/schedule/resource-impact as ResourcePage, not a new model tool or general natural-language resource query. No new paid model, clinical writer, registry function or research gate. Source 8d5886d1e8c598a4dc9c4f4659648f3f44b7ad73; browser validation pending at evidence capture.

## 2026-12-04：局部排程營運暫停（待 CI 驗證）

保留局部求解及研究用隔離測試。營運預設 `SHELTER_ENABLE_LOCAL_SCHEDULING=0`；未指定模式的排程請求預設全域，明確要求局部則拒絕，不擅自切換求解模式。預覽及套用均有伺服器端開關守衛，既有確認、交易與權限規則不變。歷史研究資料及驗收紀錄保留。


## 2026-12-06：聊天視窗關閉焦點競爭修正（候選）
前端原生 dialog 非同步 close 事件不得將已移至其他控制項的焦點搶回；保留原 Escape、鍵盤與確認行為。新增實際應用程式桌面／手機回歸，待 CI；不變更語意路由、權限、交易及研究門檻。

## 2026-12-06：M2 照護條件提案安全層（隔離候選）
既有確定性搜尋保留，新增型別／值域／控制字元／完整子句驗證，矛盾及已知歧義零模型呼叫。未知改寫最多一次 adapter 提案、逐子句核對原文及已知條件，永遠只回傳未確認候選，不能直接執行。JSON 合法不代表語意忠實；真實 Gemini、權限／用量台帳及人工確認介面尚未接線。15/15 新舊本機測試通過，不是全 N2 驗收。

## 2026-12-06：M2 手動逐子句確認（候選）
必要照護條件預覽沿用 manager-only 隔離展示 API 與既有 parser；已知子句鎖定、未知子句必須逐一人工改寫，browse 重新驗證全部原始子句與既有結構化限制，不能自動放寬。取消或修改輸入不執行搜尋；外部模型只有未確認提案測試介面，真實 transport 暫停（歷史未對帳且無預留）。新 HTTP、純規則及瀏覽器測試待 CI；不代表全 N2 完成。

Actual isolated authenticated CLIP/XGBoost HTTP and 390px browser review parity added to the existing native suite; no extra workflow or external model. Pending exact candidate CI.


## PR38 — CGPT-38-02 incident polarity and ambiguity (candidate, pending HTTP acceptance)
Existing chat_incident.py assessment reuses the category patterns and Observation/ModelCategory schemas. Negated symptom spans are not positive observations; negative care actions (沒喝水、沒有吃飯) remain distinct. Explicit contrast can retain a unique affirmative category; unclear scope, multiple categories, unresolved vague wording and uncertain symptoms clarify rather than choose a result. Existing chat_agent.py routes explicit tasks/outcomes, queries, recovery and amendments separately; model fallback stays category-only, explicit-report gated, deidentified and owner-task scoped. No new report type, model-selected entity/outcome, draft confirmation bypass, or manager approval changes. Original observation remains unchanged when a user selects an authorized task and explicit outcome. Candidate HTTP tests cover no draft/report, mixed suggestion-only, role, model abstention and confirmation; exact CI pending. Does not claim general language comprehension or formal benchmark acceptance.

- Corrective routing precedence: a vague-only phrase that the existing subject-free care-outcome grammar identifies as a unique defined outcome (e.g. postoperative abnormality) defers to the original route and confirmation boundary; negated or ambiguous incident status never uses this exception. Exact HTTP acceptance pending; original operational corpus unchanged.

- Additional ordinary negation scope: existing category assessment masks negated mentions with observation verbs and optional subject/wound context, and rejects contradictory repeated symptoms; double-negated negative care actions are not abnormal observations. Vague-only exact outcome precedence requires a unique existing workflow label and exact known outcome, not implicit active subject alone. Expanded HTTP guard tests retained; candidate CI pending.


## Operational candidate — contextual amendment reason (2026-12-10)

While a version-bound completed-report amendment is waiting for its reason, a narrowly recognized retrospective correction explanation may fill that slot without a literal 原因 prefix. A bare number without a candidate selection is clarification, not confirmation. The existing owner/version resolution, canonical preview, explicit confirmation and administrator review remain authoritative. New HTTP regression is pending execution; this does not broaden the frozen semantic benchmark or claim full natural-language coverage.

- Third candidate: only a bound amendment collection accepts the conversational correction prefix (e.g. 牠其實是健康的), still using the existing allowed outcome resolver. An ambiguous or unrecognized contextual result asks for a valid choice without selecting an outcome or invoking the model. Expose typed missing-slot metadata to the composer. Existing ownership, version, canonical preview, explicit confirmation and review rules unchanged. Exact HTTP regression pending.

- Fourth candidate: reuse care_dialogue.choices with exactly the bound task label, accept only a unique valid code. Contradictory/negative-only descriptions and unknown outcomes clarify. Extended HTTP covers ambiguity, normal care grammar and interrupted read. Existing explicit confirmation required. No formal benchmark change. Pending CI.
