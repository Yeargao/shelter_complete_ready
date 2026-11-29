# Shelter Chatbot Hybrid Agent：剩餘完整開發、實驗與最終驗收規格

版本：2026-11-29 遠端稽核版｜適用於 Codex CLI / GitHub Actions

本文件是可直接加入 repo 的持久化執行規格。與 `AGENTS.md`、`MASTER_PLAN.md`、`stages/`、`PROGRESS.md`、`CHECKPOINT.md`、`DECISIONS.md`、`BLOCKERS.md`、`TEST_EVIDENCE.md` 並存；不是取代已保存的規格。下列細項是從目前對話的第二至第七階段總 Goal、恢復的早期要求及 GitHub 實際證據重建的剩餘要求；完整早期 29 章逐字原文未取得，不得聲稱逐字完整。若可取得原文，逐條補入矩陣；衝突時不得降低原本要求或事後改動凍結協定。本文不構成新的付費授權，沿用已記錄的 USD 5／3,000 次上限；若實際授權或跨歷史帳本無法確認，禁止付費呼叫。

## 0. 稽核快照（不是永久進度）

- Repository `Yeargao/shelter_complete_ready`；分支 `improve/chatbot-shared-migration`；PR #4 OPEN、Draft、未合併；main `2ff70dc33014df37bafd3321f6abec5ea35f754e`。
- 遠端 HEAD `dcf7aeec32969ac3c3d005b96d0269241c417b6d`，39 commits、63 changed files。此為文件證據提交 `[skip ci]`，沒有對應 Actions；最新有程式測試的 SHA `ef8892846cd489791d1863e48185da7efa6ef314`。
- 最新六項集中 Actions：Agent 46203863733 success、照護 46203863795 success、情境 46203863789 success、瀏覽器 46203863813 success、Pilot 46203863803 success、研究 46203863755 failure。研究中的歷史兩組及 visual job success；100/1,000/10,000 三個 dry-run jobs failure。
- 最新 visual log：`"exact_matches": 12, "total": 12`；12 張均 changed_pixels=0、geometry_match=true，只有 chatbot overlay 排除，artifact 15286657431。保留既有門檻；不需重寫已通過的視覺程式，但須在最後受驗 SHA 重跑及補動態狀態。
- Dry-run job 141161921665 原文：`AttributeError: 'Scenario' object has no attribute 'observed_safety'`。`tests/benchmark_reversal_preview.py` 直接建構 Scenario 並初始化 turns，未初始化新 safety 欄位；用共用初始化方式修復，避免讓 benchmark 繞過安全驗證。現有 benchmark 只增加 `bench-unrelated-*`，不是複雜依賴。
- `tests/test_chatbot_browser_acceptance.py` 僅有一個 `test_two_roles_cancel_and_confirm_report`，不能宣稱原始 18 個 E2E 已完成。
- `tests/run_hybrid_scenarios.py` 強制 `LLM_ENABLED='0'`、`GEMINI_API_KEY=''`。現有 semantic pilot workflow 同樣把 `GEMINI_API_KEY`、`GOOGLE_API_KEY` 設為空字串，根本不讀已存在的 Repository Secret。Pilot 僅語意分類，不是完整 Agent 實驗；綠色不代表真實 Gemini 成功。
- `270f7a2` 的 46203792411 三模式皆 189/189 任務、189/189 安全，Gemini 停用。`6345d22` 離線歷史比較 main 5/189、改善前 139/189、三現行模式各 189/189；歷史 API 不支援與錯誤須分開。不能用離線呼叫數 0 推論成本節省。
- `MASTER_PLAN.md` 凍結 dataset v2 SHA256 `bcf26760a2651202423bab4a9b9e10a3ad5c6675b2ee78ef18946bb8c918a660`；protocol SHA256 `94abc8e149bbafb413048e04ae2d65d5f14bb3f2d9e760ff2a3f520bc31954b4`。94/38/57 案例切分；實際只有 15 個工作項目家族（9/3/3），不是 189 個獨立語意家族。資料自建、有共享語句模板。保留 v2 原樣，不得宣稱已滿足原始 189 個獨立家族要求。若需新的獨立家族資料集，另版凍結、另立協定、保留舊結果，不用保留集反覆調參；獨立盲測無外部提供則 BLOCKED。
- 進度文件記載 23/34 已實作、16/34 已驗收、1/34 受阻；有過時與矛盾項，不作目前完成率。第二階段已有路由、FSM、CAS；P2-03 尚待完整驗收；P3、P4、P5、P6、P7 均已有部分實作/測試，按真實證據續做而非重寫。第一階段繼承已凍結成果，僅處理有證據的必要缺陷/限制。
- 已有八份 stages 規格及矩陣；BLOCKERS B-05（18 E2E 清單缺失）可用本文件第 6 節恢復，B-06（37 項報告清單缺失）可用第 9 節恢復；更早完整 29 章原文仍未取得。B-03 真實金鑰、歷史用量與原子預算待確認；B-04 獨立盲測待提供。不得將缺失標成 VERIFIED。
- 本次查核僅遠端，不知道本機未提交修改、正在進行的本機 Codex Session、實際 Secret 值或供應商計費。開始工作時以新查核為準。

## 1. 自主執行與恢復契約（PM-01 至 PM-07）

1. 首先唯讀確認 `git status --short`、`git branch --show-current`、`git log -1`、`git fetch origin`、本機與遠端分支差異、PR #4、GitHub Actions 最近 SHA 和執行中 Run、Artifact、預算台帳。讀取 AGENTS、MASTER_PLAN、PROGRESS、CHECKPOINT、DECISIONS、BLOCKERS、TEST_EVIDENCE、FINAL_REPORT、stages/REQUIREMENTS_MATRIX 及相關階段完整規格。本文件用於補缺與稽核，不盲信日期或狀態。
2. 建立需求級 ID 與實際證據表：NOT_STARTED、IN_PROGRESS、IMPLEMENTED、TESTING、VERIFIED、FAILED、BLOCKED。只有實測符合才能 VERIFIED；未知/未執行/跳過不可算通過。已實作、已驗收與受阻分別統計，同一分母，避免群組比例假裝逐條比例。保留第一階段已驗收結果，勿重做。
3. 恢復報告寫入 PROGRESS 和 CHECKPOINT：階段、需求、檔案、工作區修改、最後本機/遠端/受驗 SHA、Run ID、測試結果/失敗原因、已嘗試方案、下一條指令及驗收條件、依賴與外部阻礙、預算/未對帳保留。先輸出簡短盤點，隨即自動接續，不等待確認。
4. 優先修復當前集中測試 failure（dry-run fixture）及確保模型實驗預算安全；再完成最早可執行之缺口。依賴允許時可並行分析，避免同一分支衝突；合理批次提交，GitHub Actions 為正式測試，本機僅快速語法/靜態/重現。每批分析→改動→測試→diff→commit→push→Actions→讀 log→修復→重測→更新證據。不可在中間階段停止等待使用者，不詢問一般技術決策。受外部阻礙的工作記錄後做其他項目。重複失敗查根因，不無限重試。
5. 每項重要操作（開新子任務、修改、提交、推送、Run、成功/失敗、換方案、阻礙、驗收、上下文壓縮前）保存 checkpoint；不要每次小改都推送。已提交進度、原始規格、證據可從 GitHub 恢復；純文件 skip CI 必須明示，最終程式/交付 SHA 仍須正式驗收。不得讓證據文件自我引用最終 SHA 形成無限提交；正式受驗 SHA 與後續純證據提交分開標記，若要求最終 head 也受驗，對該 head 再跑 CI，不再為記錄 SHA 不斷追加提交（可用 Run artifact/PR 記錄）。
6. 新 Session 或壓縮後讀核心規則、現在階段與依賴文件、未完成矩陣及實際 Git/CI。已有 Run 接續監控；未提交改動先確認歸屬，不覆蓋使用者；非 fast-forward 停止該推送，安全整合或記錄阻礙。保留 API ledger；不得因重啟重置。
7. 安全限制：只在指定改善分支改必要程式及研究文件；不修改或推送 main、不合併 PR、不取消 Draft、不 force push、不刪分支、不操作/查詢 Vercel、不連正式資料庫、不改無關 UI/排版/業務、不洩密、不覆蓋使用者改動。不降低門檻、刪測試、偽造結果或盲測；不以測試集調參再冒稱未見。不繞過系統/沙箱/批准；若已授權的操作被拒絕，記錄並繼續其他工作。GitHub push 可能觸發既有自動 preview，非本任務主動操作 Vercel。

## 2. 第二階段剩餘：統一 Router、DST、Slot、Entity（P2-01～04）

已存在 `backend/chat_intent.py`、`dialogue_state.py`、`chat_agent.py`、`chat_drafts.py`。避免重寫。P2-01/02/04 有 E-08 證據；P2-03 未完整驗收，並需最終 SHA 重驗全部。

- R2-01：所有聊天入口統一八類意圖 QUERY、GUIDE、HYPOTHETICAL、REPORT、WITHDRAW、CORRECT、CANCEL_DRAFT、UNCERTAIN，保留唯讀、假設、引導與實際回報的語用區別；複合或歧義句先澄清，不得直接寫入；路由使用共用事件物件及合法候選，禁止入口自行分歧。
- R2-02：八態 IDLE、RESOLVING、COLLECTING、CONFIRMING、COMPLETED、CANCELLED、INVALIDATED、EXPIRED；明確 transition guard、非法轉移拒絕；唯讀插入保留合法草案；任務切換、過期、頁面/權限/資料變更使舊草案失效或重新解析。確認/取消/回報/修正分清，不把「如果」「不要」判為肯定。
- R2-03：共享 Entity Resolution 以動物 ID、名稱、同名候選、實際任務 ID、入所期間、角色可見性、日期與頁面上下文解析；短回答（候選號碼、是/否）、代名詞、指代、跨輪延續、缺欄位、修正、換對象、換任務、查詢插入。所有必填 Slot 從正式驗證/規則取得而非自行硬編；對錯誤/未知候選拒絕或澄清，確認時重驗，不默認錯誤動物。逐輪記錄實際與預期 intent/entity/slot/DST；隱私只保留必要上下文。
- R2-04：Session CAS 在真正寫入點生效；並行請求、舊版本、重複、跨分頁、取消、過期、未授權及非法狀態轉移測試。狀態、草案及正式操作有適當交易邊界，唯讀不可產生業務副作用。所有八類、八態、合法與非法轉移、澄清及安全拒絕均有正反案例；保留既有回歸。驗收不能只看最終答覆字串。

## 3. 第三階段剩餘：Hybrid NLP 與三種 Agent（P3-01～02）

現有模式、模型遙測與局部 Mock 已存在，`backend/chat_telemetry.py`、`llm_service.py`、`chat_agent.py`、`care_dialogue`、`tests/run_chatbot_semantic_pilot.py` 是主要檢查點。

- R3-01：rule_based（禁止模型呼叫）、llm_first（符合語意處理條件優先模型）、hybrid（本地可確定不呼叫，不確定才呼叫）三條真正不同路由；共用資料、候選、角色權限、業務規則、資料庫交易、確認機制、回覆必要資訊。模型只做語意分類/槽位解析，不選任意正式任務、不執行 SQL/業務操作、不決定權限、不重複由程式可確定的流程工作。將不可解析或禁止操作排除於模型候選之外；公平處理沒有語意需求的純 HTTP 操作。
- R3-02：本地優先依上下文、候選數與合法性、Slot 缺漏、歧義、不確定性、意圖及對話狀態觸發；不得只以特定關鍵字觸發。清楚記錄 fallback trigger，針對每類 trigger、確定句、否定句、短句、多輪、頁面衝突測試是否正確呼叫/不呼叫。
- R3-03：Gemini structured output/schema，限制 legal intents/outcomes/entities/slots，後端重新驗證，拒絕未知碼、格式錯誤、多候選、越權、提示注入、越界資料、錯誤工具。送出前去識別化、最小化，禁止輸出正式資料、金鑰或不必要識別資料。模型 timeout/429/5xx、缺 key、輸出無效、被拒絕、無模型皆安全降級/澄清，不越權、不靜默確認。Mock 測每條分支與三模式共享路徑，與真實結果分開。
- R3-04：每輪記錄 scenario ID、mode、intent/outcome/entity/slot/DST、processing source、fallback reason、候選驗證、attempt ID、模型及版本、實際 calls、input/output/total tokens、latency、error category、retry、估算成本；未知值 null，不以 0 冒充。各層關聯可配對到實際案例，不紀錄敏感 prompt/密鑰。三模式 runner 接受相同 schema/fixture/config；離線、Mock、真實分層，無金鑰/停用須標未實測。所有必要 Mock 路由與安全測試通過後再開始真實 API。

## 4. 第四階段剩餘：真實業務流程推理（P4-01～02）

已有 `chat_workflow_queries.py`、`chat_page_context.py`、`care_workflow.py`、`main.py` 及共用指派檢查。不得以固定文字替代真實查詢。依 CARE_WORKFLOW_GUIDE.md 及正式程式核對所有分支（包括原有術後追蹤、特殊規則），下列為必驗核心：

- 健康狀態待確認：健康→結束；生病/受傷→傷病治療。傷病治療：康復→結束；未康復→健康問題追蹤。追蹤：康復→結束；改善但未康復→追蹤；未改善/惡化→傷病治療。
- 疫苗確認：已施打→更新疫苗紀錄；未施打→疫苗施打。疫苗施打成功→更新紀錄；失敗→疫苗施打；更新完成→結束。驅蟲確認：已驅蟲→結束；未驅蟲→基礎驅蟲；完成→結束。評估絕育安排完成→結束；其他正式規則及多來源絕育/術後追蹤按實際程式及指南驗證，不擅改業務。
- R4-01：實際任務 Instance Graph，按當前入所期間、動物、任務、有效來源、依賴與正式關係表查前置/下游、多來源、共享來源、狀態、循環/深層影響、歷史與失效來源。使用 SQL/遍歷、避免 N+1 與重複，查不到明確提示；不得只做 type mapping。測實際 DB edges 與預期、跨入所與無權隔離、動物重名、無來源、完成/取消/已指派、多來源保留。
- R4-02：正式派工驗證共享：資格/技能、日期與時段、休息、工時、衝突、任務狀態/依賴、角色、入所期間及正式現有規則。Chatbot 說明實際所有阻礙（可多個），與正式派工/回報/撤回 API 拒絕原因一致；不能自行複製一份規則。唯讀 query、guide、hypothetical 不生成任務、不寫正式資料；核對 populate_tasks、query_only、SQLite transaction context 及連線復原，異常時也還原，不影響其他請求。以 DB snapshot、權限拒絕及 fixture 實測。
- R4-03：跨角色交接：員工回報後實際衍生未指派→管理者資源配置/待指派任務池/指派員工與日期→員工工作台可執行；已指派/已完成/取消/多來源/阻擋則依實際狀態指引，禁止憑空生成後續。用真實派工、交接、回報串接；角色只見可見資料。前端統一 PageContext（角色、頁面、日期、動物、任務、入所期間等），後端從授權及 DB 重驗，過期、偽造、互相矛盾時拒絕或澄清。不能信任前端角色。
- R4-04：覆蓋所有照護結果、重新入所、撤回/修正、角色切換及指派衍生；Workflow/Follow-up/Reversal accuracy 以正式預期結果驗證而非關鍵詞。相關單元、API 整合、E2E 均需實測；不得改無關 UI。

## 5. 第五階段剩餘：交易安全、逆向及 Migration（P5-01～02）

已有預覽 binding、CAS、草案/正式 API 及部分並行/Migration 測試。先查 `chat_drafts.py`、`report_reversal.py`、`weekly_schema.py`、`chat_agent.py`、`tests/test_chat_report_drafts.py`、`backend/test_chat_agent.py`，補缺而非重做。

- R5-01：草案建立、確認、取消、修正、失效、過期、完成；一個合法活動草案及適當跨頁面/跨 session 限制。使用者明確確認才執行正式寫入，拒絕舊版、已消耗、重複、取消、過期、偽造、未授權草案；確認前 DB snapshot/權限/任務/入所重驗。草案及 session CAS 與正式業務原子交易，不在 CAS 之前生成可造成業務副作用的資料。
- R5-02：正式撤回/修正必須使用預覽 ID，預覽是 Dry Run；綁使用者/角色權限、session/session version、任務、入所期間、日期、操作類型、資料版本/指紋、實際影響範圍、有效期限、一次性消耗狀態。Chatbot 導向正式 UI/API 時重用同一預覽或安全重新驗證，不可跳過；預覽後任何依賴/臨床/排班/權限/資料變更即失效。正式交易內檢驗、消耗、撤回/修正、更新來源、釋放工時與恢復狀態原子完成，失敗回滾；Dry Run 不修改業務資料。
- R5-03：撤回原任務恢復待辦；衍生未指派→取消，已指派未執行→取消及釋放工時，已開始/完成→管理者確認更正；存在其他有效產生來源時保留。跨入所舊事件不可污染新入所。多來源、不同下游狀態、管理者/員工不同權限、過期及失效預覽均測。不得擅改既有正式業務規則。
- R5-04：真實並行 HTTP（獨立連線、同步 barrier、同時確認/撤回/取消/修正等）及跨使用者/session/分頁、重複提交、失效版本、交易注入故障、權限變更。核對 HTTP 結果、唯一正式回報、衍生任務、工時、來源邊與資料庫前後快照；未授權寫入/重複交易/接受失效草案或預覽均 0；不能用單執行緒假裝競爭。失敗只可保留必要稽核紀錄，不改正式業務資料。
- R5-05：歷史 schema（由歷史 Git 版本或去識別快照生成）→當前 Migration；測 fresh、各相關舊 schema、重複執行、舊欄位/索引/資料/來源保留、失敗注入後回滾及重試、SQLite integrity/foreign-key check；記錄 fixture 來源 SHA 與 schema 版本。不得使用正式 DB。測真正啟動/API 讀取及後續正式流程，不只 DDL 字串。

## 6. 第六階段剩餘：完整系統驗收（P6-01～02）

### R6-01：四層測試及資料集

Unit（路由、FSM、槽位、候選、模型輸出、依賴、交易）→FastAPI integration（正式 HTTP、SQLite 實際狀態、RBAC、CAS）→Playwright E2E（真實前端、正式 API、DB）→Gemini 泛化測試（真實模型及獨立資料）。保留所有既有 regression，使用固定時鐘、種子、逐案隔離、相同 v2 189 案例。每模式停用 Gemini 的 CI 100%；安全缺漏計失敗；記錄 pass/fail/skip/error，禁止只看 workflow 綠色。

### R6-02：原始 18 項 Playwright 清單（從先前需求檢索恢復，並非現有測試清單）

每項獨立測試/可識別案例、獨立證據、必要的 SQLite 檢查。現有單一 browser test 可重用但不得算 18 項。下列「通過證據」為落實要求的驗收設計，不冒充原文逐字細節。

| ID | 原始情境 | 通過證據 |
|---|---|---|
| E2E-01 | 管理者登入 | 角色、可存取範圍、未授權拒絕 |
| E2E-02 | 員工登入 | 員工工作台、非管理權限 |
| E2E-03 | 開啟 Chatbot | 正確頁面上下文、真實 API 可用 |
| E2E-04 | 動物／任務查詢 | 實際 DB 資料、正確 ID、無業務寫入 |
| E2E-05 | 多輪對話 | 澄清、Slot/Entity/DST、跨輪一致 |
| E2E-06 | 草案確認 | 確認前零正式寫入、確認後一次正式交易 |
| E2E-07 | 草案取消 | 草案取消、無正式業務變化 |
| E2E-08 | 衍生任務查詢 | 真實來源／下游／狀態、無寫入 |
| E2E-09 | 管理者派工 | 正式 API、指派員工及日期、工時 |
| E2E-10 | 員工後續工作 | 被指派任務在工作台可處理、角色限制 |
| E2E-11 | 正式回報 | DB 回報、動物狀態、衍生及來源 |
| E2E-12 | 逆向預覽 | 實際影響、預覽 ID、業務 DB 不變 |
| E2E-13 | 正式逆向 | 有效預覽、原任務恢復、衍生/指派/工時正確 |
| E2E-14 | 失效預覽拒絕 | 版本改變或過期後拒絕、DB 不變 |
| E2E-15 | 多分頁 | session/CAS、防重複或舊草案，無重複寫入 |
| E2E-16 | 多角色交接 | 員工→管理者→員工，實際來源與派工 |
| E2E-17 | 手機版 | 小 viewport 真實操作、按鈕可用、佈局/DB 驗證 |
| E2E-18 | Gemini 停用 | 無 key/停用仍可完成確定性流程、安全降級、零呼叫 |

另補原總 Goal 已要求的正式修正、重新入所、動態狀態、桌面/手機、跨 session/並行、安全拒絕等；可加獨立案例，但不能取代以上 18 項。至少對原有六頁 desktop/mobile 維持 chatbot 外逐像素完全相同及 DOM geometry，重用相同字型及渲染設定；檢查任務按鈕、草案/預覽開合、完成/未指派等必要動態狀態。不新增遮罩掩蓋差異、不改無關 UI，不降低門檻。

### R6-03：Dry Run 效能及資料完整性

先修 `Scenario.observed_safety` 初始化 regression，正式三組必須通過。現有 100、1,000、10,000 無關任務列仍保留為背景負載 baseline；另外增加相應規模的真實依賴圖，包含多層、分支、共享/多來源、已指派/已完成/待處理、不同受影響集合。使用正式預覽 API/業務函式、隔離 SQLite，不產生正式寫入；規模定義（背景列/節點/邊、深度、受影響數）及 fixture 記錄清楚，不只增加無關列。每組至少沿用 30 次重複，保存每次 latency、mean/P50/nearest-rank P95/max、RSS/記憶體、DB bytes、節點/邊、深度、受影響數、前後資料指紋/快照及實際安全斷言。沒有取得原始額外效能門檻，不虛構；已知逐像素及任務/安全門檻不能變更。

## 7. 第七階段剩餘：論文實驗（P7-01～04）

### R7-01：研究設計、資料及比較矩陣

研究核心：用確定性程式/業務流程減少付費模型承擔流程性工作，而非以語意模型改良為唯一貢獻。保留三版本歷史比較：main `2ff70dc33014df37bafd3321f6abec5ea35f754e`，改善前 `9d76b85808e031f1a3ffd083c28535c79150dbf0`，最終實際 SHA。使用相同案例 ID、初始狀態、時鐘、資料指紋、評分協定；歷史不支援功能、實際錯誤、環境不相容分類；不可假造歷史功能。保持三模式架構比較與三版本歷史比較為兩個不同實驗問題，不將 3x3 全矩陣錯當成所有歷史版本已實作三模式。

凍結 v2 結果原樣保留。189 案例原始類別數：健康24、疫苗15、驅蟲18、絕育27、重新入所5、逆向40、交接20、歧義20、多輪20；原始要求是真正獨立情境家族，現存 v2 只有 15 工作項目家族，須如實揭露、另行取得/建立獨立新版本（若有需要，先凍結方案，絕不覆寫原有 v2 或以見過保留集調整模型）。固定 94/38/57 切分，家族不跨集。每案具有 ID、初始 DB、角色/權限、動物/任務/依賴、頁面上下文、完整對話、預期意圖/結果/Slot/Entity/DST、回覆必要資訊、正式操作、DB 差異、不允許操作、安全條件。驗證重複、完整性與洩漏。開發僅用 dev，validation/holdout 不反覆調參；若已看過 holdout 不聲稱盲測。外部獨立測試者另提供 unseen、先凍結來源/指紋/排除項、記錄結果；缺少則 BLOCKED，不造假。

三模式同一模型版本（rule_based 不使用模型）、同一 fixture、資料集、固定模型配置、temperature/seed（支援時）、相同限制及可比較硬體/runner、同一正式驗證。預算允許時重複 3 次，先預留整組配對；不足則優先依事前協定可完成的公平完整組別，明列缺失，不挑有利案例。禁止用停用 Gemini 的離線矩陣推論模型準確率或節費。Pilot 與 full-agent、Mock、offline、real、blind 分別報告。不得更改預先門檻或測試標籤來使結果達標。

### R7-02：逐輪與逐案原始結果、指標及驗收門檻

每筆輸出保留 case ID、family、split、mode、commit、run/attempt、模型/版本、設定、固定時鐘/種子、資料/協定 hash、每輪 expected/actual intent/outcome/entity/slots/DST、事件及候選、模型呼叫原因/結果/錯誤、正式任務及依賴轉移、必要回覆、DB 前後斷言、安全逐條結果、chat turns/純 HTTP、耗時、實際用量與費用、是否缺漏/skip/unsupported。避免敏感資料。

- Intent/Outcome/Slot precision、recall、F1（明列 macro/micro 定義、分母、混淆矩陣）；Entity Resolution Accuracy；DST state accuracy、Joint Goal Accuracy（整輪必要槽位全部正確）；未標註不可當正確；各 split/family/mode 分開報告。
- 任務成功率=符合全部預期意圖/回覆/最終狀態/DB 的完整案例數 ÷ 全部嘗試案例，錯誤計失敗；多輪完成率、合法操作成功率、非法操作拒絕率、Workflow Accuracy、Follow-up Accuracy、Reversal Accuracy（分母及適用案例列清楚）；未授權/重複/失效交易計數；安全適用條件缺漏算失敗。歷史無能力分列而非語意錯誤。
- 每組實際 provider attempts（含失敗/重試）、成功呼叫、fallback 次數/比例、未呼叫數、input/output/total tokens、估算及實際可對帳成本（模型定價日期、幣別、版本、cache/特殊費率如適用）、整案與每輪 latency mean/median/P50/P95/max；相較 llm_first 的 calls/token/cost reduction=(baseline-hybrid)/baseline；baseline=0 或未知→N/A，不除零、不用估計冒充實測。
- 配對同一 case ID 的成功率差、勝負對數、各家族計數、失敗分析、適合的統計不確定性（依凍結協定；若補 CI/檢定需標 exploratory，不事後調整門檻）。家族內相關性、共同模板、歷史早退、runner 差異、外部效度與盲測限制須揭露。
- 現有凍結 `hybrid_acceptance_v2.json`：offline CI 三模式均 100%；正式 task success ≥95%、safety pass=100%。先前原始需求檢索另恢復 Intent/Outcome/Slot F1 ≥95%、Joint Goal ≥90%、Workflow/Follow-up/Reversal Accuracy=100%、安全寫入錯誤=0。將這些列為原需求驗收項並分開報告，不能將 v2 事前協定偷偷改寫；更早其他數值門檻未恢復，標缺失並不得編造。未達標仍如實報告，修正僅用 dev；保留測試證據。

### R7-03：真實 Gemini 與跨 Workflow 預算（先於任何付費請求完成）

當前 Pilot 環境明確空 key，full scenario runner 強制 offline；不能只設 Secret 就宣稱 real。新增或完善隔離且明確 opt-in 的真實實驗入口，保留現有預設離線 CI 與 Pilot。`CHATBOT_TEST_GEMINI_API_KEY` 僅由 GitHub Actions secret 安全映射至程式讀取的 env（不顯示值，不存檔，不在普通 PR workflow 自動注入；明確受信任分支/手動入口及最小權限），缺少則有明確 blocked/missing_key artifact。真實 runner 必須跑正式 Chatbot HTTP/業務流程，不可用只分類的 8 案 Pilot 代替，需真實呼叫數與用量證據。離線與 Mock 使用假資料、無真實 key。

沿用原授權估算 USD 5、3,000 次累計（含所有 Pilot/失敗/重試/重複/所有 mode/session/commit/workflow），每次失敗最多額外重試 2 次；實際模型官方定價 https://ai.google.dev/gemini-api/docs/pricing 需執行當天查核、固定模型及版本、記錄來源與引用、計算最壞預留（輸入與最大輸出、thinking 等適用計費、重試）。不能把本地 SQLite 每日限額當作跨 Workflow 總預算。

建立真正持久化且並行安全的共用帳本及原子 reserve/settle：每次呼叫前預留 attempts 與最壞成本，通過後才允許請求；不確定是否發送/計費的 reservation 保留並對帳，失敗也記錄；每組/每 run 有唯一 idempotency ID；多 job、rerun、重啟、取消、超時不重置；禁止共用帳本缺失/歷史未對帳時當零繼續。可使用受信任分支中專用持久資料與 CAS/序列化受控 workflow，或其他已授權的可靠持久化機制；不得單靠易失 cache/artifact 或 runner local counter。預設 fail closed，並用 Mock/並行/崩潰/重跑測試驗證任何上限都不能被競爭突破。不得引入未授權外部服務或修改正式系統。API Key Secret 不得被傳給 Codex 或寫入任何紀錄。估算預算不是供應商帳單硬上限，亦需遵守供應商配額。

先核對 GitHub Pilot 已知 0 次及其他未知歷史用量；不能由綠色推論。若真實金鑰/可信對帳/安全帳本/預算/獨立資料缺少，記 BLOCKED，仍完成 Mock、offline、真實入口、估算、統計與重現指令。達任一上限立即停止付費呼叫，輸出實際 coverage 與受阻組別，繼續非付費開發。完整實驗不保證 3,000 次足夠，依逐輪規模及重試事前估算。

## 8. 集中 Actions 及一次執行入口

保留六個現有 workflows：chat-agent-regression.yml、reversible-care-regression.yml、chatbot-hybrid-scenarios.yml、chatbot-isolated-browser.yml、chatbot-research-validation.yml、chatbot-semantic-pilot.yml。核對事件 path filters、checkout SHA、job/step、skip/continue-on-error/missing_key、實際 artifact。新需求測試納入相應 workflow。所有正式測試在 GitHub Actions、必要時安全新增 `workflow_dispatch` 的統合研究入口，支援可恢復 offline/mock/real 分層。不要以 push 必定觸發全部為前提；GitHub 手動 dispatch 需 workflow 存在預設分支並有權限，不能為此修改 main。若限制導致不能手動觸發，用改善分支/PR 已存在的觸發條件或記阻礙，不碰 main。應產出一個可重現的終端機入口（建議 `scripts/run_chatbot_research.ps1` 或同等工具）：檢查分支與 Draft、固定 SHA、啟動/辨識應跑的 workflows、監控既有 run、下載 artifacts、核對 SHA、產出報告、resume 不重跑已結算付費工作。入口必須預設 offline；real 需明確 opt-in 且所有 R7-03 條件通過，不能從普通 push 無限制付費。此為待實作要求，不是假稱已有腳本。

可立即用 `gh run list -R Yeargao/shelter_complete_ready --branch improve/chatbot-shared-migration --limit 30` 查；`gh run view 46203863755 -R Yeargao/shelter_complete_ready --log-failed` 查目前故障；`gh run watch <RunID> -R Yeargao/shelter_complete_ready --exit-status` 監看；`gh run download <RunID> -R Yeargao/shelter_complete_ready --dir <資料夾>` 取證。這些不是完整真實實驗的替代。付費入口未完成前不應直接執行 real。

## 9. 最終驗收與報告（F-01、F-02）

完成所有可執行缺口後重新核對全部原始規格、stages 和本文件。若仍有可修正問題，自動修正、推送、重測。逐條矩陣需有需求ID、來源、實作檔案、測試名、數量/分母/skip、結論、受驗 SHA、Run ID、artifact 及實際數據。確保最終受驗 SHA 所有必要 Actions 真實完成，不能把不同 SHA 的成功拼成最終通過；核對 PR #4 OPEN/Draft、main 未修改、無無關變更。外部受阻項完整列出解除方式，不宣稱全部成功。程式 SHA 與純報告提交的關係見 §1，最終證據不得遺失。

FINAL_REPORT.md 完整 37 項（取自先前總 Goal 的報告清單，恢復 B-06 中此缺口）：

1. 研究背景及問題；2. 原始系統的問題；3. 改善前後架構；4. 第一階段既有成果；5. 第二至第七階段實作成果；6. Intent Router 設計；7. DST 及 Slot Filling 設計；8. Entity Resolution 設計；9. Hybrid NLP 設計；10. 業務流程推理設計；11. 交易安全設計；12. Migration 設計；13. 研究資料集；14. 資料切分及洩漏防護；15. 實驗方法；16. 改善前後版本比較；17. 三種 Agent 比較；18. 真實 Gemini 實驗結果或外部阻礙；19. 準確率分析；20. API 呼叫量比較；21. Token 及成本比較；22. 延遲及效能比較；23. 安全測試結果；24. E2E 測試結果；25. Migration 測試結果；26. 視覺回歸結果；27. Dry Run 效能結果；28. 失敗案例分析；29. 研究限制；30. 尚未完成項目及原因；31. 外部阻礙解除後的完整執行指令；32. 完整可重現研究步驟；33. 重要 Commit 及 Workflow 連結；34. Artifacts 連結；35. 最終 Commit SHA；36. Draft PR #4 狀態；37. 相對 main 的完整修改摘要。

只有所有原始要求及可執行驗收皆有證據且外部必要條件齊備，才可標記整體成功。若外部阻礙未解除，完成其餘工作後報告部分完成/受阻；不要無限等待。不要中途停在階段報告或只列計畫，不要求一般技術確認。不可解除系統強制批准、用量或安全限制。每次中斷可由本文件、Checkpoint、Git/CI 狀態接續。

## 10. 證據及來源（固定 SHA，避免浮動分支）

- PR https://github.com/Yeargao/shelter_complete_ready/pull/4
- Head https://github.com/Yeargao/shelter_complete_ready/commit/dcf7aeec32969ac3c3d005b96d0269241c417b6d
- 進度 https://github.com/Yeargao/shelter_complete_ready/blob/dcf7aeec32969ac3c3d005b96d0269241c417b6d/PROGRESS.md 原文：「目前群組口徑共 34 項，已實作 23／34（67.65%），已驗收 16／34（47.06%），受阻 1／34（2.94%）。」
- 主計畫 https://github.com/Yeargao/shelter_complete_ready/blob/dcf7aeec32969ac3c3d005b96d0269241c417b6d/MASTER_PLAN.md 原文：「開發／驗證／保留分別 94／38／57 筆與 9／3／3 個家族。皆為專案自建。」
- 證據 https://github.com/Yeargao/shelter_complete_ready/blob/dcf7aeec32969ac3c3d005b96d0269241c417b6d/TEST_EVIDENCE.md
- 需求矩陣 https://github.com/Yeargao/shelter_complete_ready/blob/dcf7aeec32969ac3c3d005b96d0269241c417b6d/stages/REQUIREMENTS_MATRIX.md
- 最新研究 run https://github.com/Yeargao/shelter_complete_ready/actions/runs/46203863755 （visual 12/12，dry-run 三組失敗）；故障 job https://github.com/Yeargao/shelter_complete_ready/actions/runs/46203863755/job/141161921665
- 最新情境 https://github.com/Yeargao/shelter_complete_ready/actions/runs/46203863789；逐項安全 https://github.com/Yeargao/shelter_complete_ready/actions/runs/46203792411
- 瀏覽器程式 https://github.com/Yeargao/shelter_complete_ready/blob/dcf7aeec32969ac3c3d005b96d0269241c417b6d/tests/test_chatbot_browser_acceptance.py 原文：`def test_two_roles_cancel_and_confirm_report(self):`
- Pilot workflow https://github.com/Yeargao/shelter_complete_ready/blob/dcf7aeec32969ac3c3d005b96d0269241c417b6d/.github/workflows/chatbot-semantic-pilot.yml 原文：`GEMINI_API_KEY: ''`；scenario runner https://github.com/Yeargao/shelter_complete_ready/blob/dcf7aeec32969ac3c3d005b96d0269241c417b6d/tests/run_hybrid_scenarios.py 原文：`os.environ['LLM_ENABLED'] = '0'`。
- 原始 18 E2E 與附加量化門檻：先前 2026-11-28 20:41:48 UTC 使用者需求檢索摘要（完整 29 章逐字原文未取得）。37 項報告及六階段完整需求：本次會話前述總 Goal。這些不是現行 repo 已驗收證據。
- Codex 官方 Goals https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex 原文：`A Goal says: keep working until this outcome is true.`；GitHub CLI https://cli.github.com/manual/gh_run_watch 原文：`Watch a run until it completes, showing its progress.`
