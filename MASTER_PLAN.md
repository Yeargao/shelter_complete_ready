# Hybrid Agent 原始規格與驗收

## 已取得的原始規格

第一階段的來源是本執行緒已完成的 Goal，交付與驗收映射見 PROGRESS.md 和 TEST_EVIDENCE.md。執行順序為分析、修改、檢查 Diff、提交、推送指定改善分支、等待 Actions、讀取日誌、修正與重測。以最終受驗 Commit 的必要測試與既有回歸全數通過為驗收依據，並保存實測、SHA、Run ID、Artifacts 和限制。限制與恢復流程見 AGENTS.md。

| 階段 | 原始驗收條件 |
|---|---|
| 1 | P1-01 至 P1-09，CI 證據見 TEST_EVIDENCE.md |
| 2 | 八類 Intent、八態 DST、合法轉移、Entity／Slot、多輪、CAS、逐輪正反測試 |
| 3 | 三模式共用正式操作；本地優先、候選驗證、去識別、模型錯誤降級、逐輪遙測、離線／Mock／真實分層 |
| 4 | 實例圖、權限驗證後的頁面上下文、正式指派與業務解釋、全照護流程、唯讀路徑無業務寫入 |
| 5 | 草案與版本化預覽生命週期、原子性／CAS／重複／並行／權限／跨入所防護、歷史 Migration、零不安全交易 |
| 6 | 使用凍結 189 筆及固定切分並隔離；原始 18 項 E2E 或揭露清單缺失並完成可核對範圍；複雜多層 Dry Run、真實 API 和資料完整性、視覺及幾何 Artifacts |
| 7 | Git 歷史三版本與三模式公平比較；逐案資料、正確率及分類統計、Slot／Entity／DST、任務和安全、呼叫／Token／成本／延遲、配對分析、不確定性和失敗案例 |
| 最終驗收 | 逐項追蹤實作、測試數與跳過、結果、SHA、Run、Artifacts；最終 SHA 重跑所有必要 Actions；37 項研究報告及 Draft PR 核對 |

候選參考包括 CARE_WORKFLOW_GUIDE.md、README_CHAT_WORKFLOWS.md、README_CHAT_AGENT.md、CHATBOT_SEMANTIC_PILOT.md、CHATBOT_REMOTE_TEST_ENV.md 和 TEST_RESULTS.md。保留其原始內容。取得完整規格時逐條保留來源、給唯一 ID、列出明確驗收證據，並更新總數。

## 凍結研究基線

- [資料集 v2.0](tests/scenarios/hybrid_workflow_v2.json)，SHA-256 `bcf26760a2651202423bab4a9b9e10a3ad5c6675b2ee78ef18946bb8c918a660`。開發／驗證／保留分別 94／38／57 筆與 9／3／3 個家族。皆為專案自建。
- [驗收規格 v2.0](tests/scenarios/hybrid_acceptance_v2.json)，SHA-256 `94abc8e149bbafb413048e04ae2d65d5f14bb3f2d9e760ff2a3f520bc31954b4`。三模式停用 Gemini 的 CI 各 100%。正式實驗門檻為任務成功率至少 95% 和安全通過率 100%。
- 同一批凍結案例與設定比較三模式，報告成對成功率差與家族計數。任務以完整案例計算，錯誤計入失敗。安全以指定案例計算，缺漏觀察計入失敗。延遲報中位數與 nearest-rank p95，另記聊天輪次、純 HTTP 案例以及實際模型用量。缺失遙測留空並註明。
- 保留集不供反覆調參。盲測需獨立供應並先凍結來源、指紋及排除項。後續失敗不能成為更改凍結基線的理由。

分支歷史的 dbffd2d 與 335f63c 分別以 Phase 2、Phase 3 命名。檢查 Diff 後，前者是可撤銷照護與排班文件，後者是聊天使用者流程修改。這兩筆提交可作候選實作證據；研究階段以此後使用者的完整 Goal 條文為準。

## 研究延伸與停止條件

第二至第七階段以本執行緒的新 Goal 及後續 Gemini 授權為來源。繼承第一階段 189 筆及 15 個工作項目家族的實際凍結定義。全程持續執行可做項目及正式 CI。危險或未授權操作、實驗和資料均依 AGENTS.md 限制。外部阻礙另記，完整研究不得標記成功直到逐項證據齊備。

Gemini 累計上限 3,000 次、估算 USD 5。每次失敗最多額外重試 2 次，所有 Pilot、測試、重試、重複實驗計入。預算允許且兩模型模式同一固定版本時執行三次。先查官方定價並發布配置和充足的公平整組預留；不得執行個別有利切片。實作原子額度保留，跨 Workflow 維持帳本，核對已發生及未對帳用量。達任一上限停止付費呼叫，其餘工作繼續。

## 原始要求保存及依賴

規格來源為本工作對話可取得的 Goal、恢復指令、永久規格補充、凍結驗收 JSON、既有開發與測試文件。未定位的更早逐條原文記為缺失。下列條文與八份階段文件以相同 ID 對應。

### 1 研究資料集與驗收架構

[獨立規格](stages/01_DATASET.md)。凍結、可重現、依工作項目家族隔離的研究基準。 第一階段既有工作及工作項目分組定義。 後續各模式、基準版本和實驗使用同一份 v2.0；保留 v1 供稽核。

- **P1-01** 以工作項目為家族審計 189 筆及 15 家族，含結果、角色、撤銷、交接和多輪變體。
- **P1-02** 每案保存初始資料、角色、任務依賴、輸入輪次、意圖、預期回應／狀態、資料庫斷言及安全條件。
- **P1-03** 開發／驗證／保留固定 94／38／57 筆，家族 9／3／3 且無交集。開發及調參僅用開發資料，保留集依預定評估。
- **P1-04** 固定時鐘，各案例在獨立合成 SQLite 初始化與清理，驗證資料完整性。
- **P1-05** 檢查格式、完整性、重複、家族洩漏。
- **P1-06** CI 停用 Gemini，三模式各 100%；正式任務成功率至少 95%，安全 100%。錯誤計入任務失敗，安全缺漏計入失敗。
- **P1-07** 保留既有瀏覽器、對話、照護、Migration、研究回歸。
- **P1-08** 保存版本、資料與協定指紋、Run ID、受驗 SHA 及結果。
- **P1-09** 區分合成資料及獨立盲測；盲測另凍結來源、指紋與排除項。

### 2 Intent Router、DST、Slot Filling 及 Entity Resolution

[獨立規格](stages/02_ROUTER_DST.md)。以共享分類、對話狀態機和實體辨識維持跨輪業務正確性。 第一階段固定案例及正式資料庫介面。 第三至五階段沿用分類碼、狀態與轉移、實體範圍、session CAS。

- **P2-01** 八類 Intent，各入口使用一致分類，逐輪標記並檢查目標意圖。
- **P2-02** 八態 DST 限制合法轉移，覆蓋澄清、草案、確認、取消、完成及失效。唯讀中斷可保留合法草案。
- **P2-03** Entity／Slot 跨輪保留與更新，處理同名、未知、換對象、日期、缺欄位、失效及角色可見性。逐輪驗證澄清及拒絕。
- **P2-04** Session 版本 CAS 在寫入時生效。並行、舊版本、未經授權及非法轉移有正反測試。

### 3 Hybrid NLP 及三種 Agent 架構

[獨立規格](stages/03_HYBRID_NLP.md)。三種架構對等比較，共用實際操作與安全閘門。 階段 1 凍結配置、階段 2 意圖／實體／狀態、階段 5 交易防護。 第七階段繼承三模式、候選守門、模型結果和逐輪用量結構。

- **P3-01** rule_based、llm_first、hybrid 共用正式操作。混合模式本地優先，模型輸入去識別，只允許合法候選，異常、無效回覆、無權候選須安全降級。
- **P3-02** 分開離線、Mock、真實 Gemini；逐輪保存路由來源、實際模型嘗試、模型版本、實際輸入／輸出 Token、失敗及降級。未知值與零分開；離線成功不能推論模型效益。

### 4 實際業務流程推理

[獨立規格](stages/04_WORKFLOW.md)。以實際入所期間和正式任務依賴為基礎解釋業務。 階段 2 的實體和授權；正式照護、任務與人員資料。 階段 5 使用同一正式資料與驗證，階段 6 使用實例驗收。

- **P4-01** 使用當前入所期間內的真實任務圖、來源、下游、阻礙及角色交接。照護流程涵蓋健康、傷病與追蹤、疫苗、驅蟲、絕育及術後追蹤。排除跨入所失效及不可見任務。
- **P4-02** 頁面上下文須核對授權及實體。指派診斷共享正式資格、技能、時段、休息、工時規則並解釋原因。唯讀只能讀取業務資料，禁止生成任務或異動回報。

### 5 完整交易安全及 Migration

[獨立規格](stages/05_TRANSACTION.md)。草案、版本化預覽和正式操作維持可稽核、原子及一致的生命週期。 階段 2 的 CAS、階段 4 正式業務流程及歷史 SQLite。 階段 6、7 使用受驗交易防護與 Migration 證據。

- **P5-01** 草案與版本化預覽須綁合法角色、會話、任務及當次入所。測試確認、取消、到期、重複、舊預覽、並行和越權；反向操作原子更新回報、任務及下游影響。
- **P5-02** 從歷史 schema 升級，驗證初始、重複、故障回滾及重試、資料與來源保存、完整性；指定安全案例須零不安全交易。

### 6 完整系統驗收

[獨立規格](stages/06_SYSTEM_TEST.md)。對同一受驗 SHA 執行隔離的完整 HTTP、資料、瀏覽器與效能驗收。 階段 1 固定資料和規格；階段 2–5 系統功能。 最終驗收繼承測試分母、跳過清單、結果、SHA、Run 與 Artifact。

- **P6-01** 凍結 189 筆及切分，隔離 SQLite，三模式各 100%。瀏覽器涵蓋可查證的跨角色操作與交易；保留原要求 18 項，逐項清單待取得。桌面／手機、DOM、幾何與視覺證據；既有非聊天頁逐像素門檻不變。
- **P6-02** 100／1,000／10,000 規模執行複雜多層 Dry Run，保存重複測量與資料無異動證據，覆蓋真實 API 介面與資料完整性。

### 7 完整論文實驗

[獨立規格](stages/07_EXPERIMENT.md)。以凍結公平設計量化歷史演進與架構差異，保存不確定性與失敗案例。 階段 1 的驗收協定和切分，階段 2–5 的遙測與操作，階段 6 的隔離工具。 最終報告採用原始結果、配置、來源、限制與統計。

- **P7-01** 三個 Git 版本與三模式公平比較，同一批凍結案例與同設定；保留逐案結果。正式模型模式同一固定版本，額度足夠時做三次，預先保留公平整組預算。
- **P7-02** 報告正確率及分類統計、Slot／Entity／DST、任務成功、指定安全案例、聊天輪次及純 HTTP、延遲中位數及 nearest-rank p95、實際呼叫／輸入輸出 Token／成本。報告配對成功差、家族計數、不確定性及失敗案例。任務 ≥95%，安全 100%。
- **P7-03** Gemini 跨 Session／Commit／Action 共用 3,000 次與估算 USD 5 上限；每次失敗最多額外重試 2 次，全部入帳。查官方定價及固定模型，先做原子持久化額度保留，不得釋出未對帳額度，確認金鑰與用量後才啟動。
- **P7-04** 不接觸保留資料進行調參。獨立測試者另提供從未見的盲測，事先凍結來源、指紋及排除項，再保存實測。

### 8 最終完整驗收及研究報告

[獨立規格](stages/08_FINAL_VALIDATION.md)。原始需求逐條可稽核，最終報告只採可驗證證據。 階段 1–7 每項證據與原始來源；重查全部規格。 GitHub 可恢復規格、程式、進度、驗收和研究證據。

- **F-01** 逐項對應實作、測試數與跳過、結論、SHA、Run、Artifacts。對最終程式 SHA 執行全部必要 Actions，核對 checkout SHA、日誌、資料與指紋、追蹤缺失與阻礙。
- **F-02** 完成含原始要求 37 項的研究報告，保留方法、資料與結果、失敗、不確定性、限制及重現指令。推送指定分支，確保 PR #4 開啟且為 Draft；尚有外部阻礙時不宣告整體完成。

### 重用版本及操作方式

| 階段流向 | 固定輸入及使用方式 |
|---|---|
| 1 → 2–7 | `tests/scenarios/hybrid_workflow_v2.json` 和 `tests/scenarios/hybrid_acceptance_v2.json` v2.0，兩份雜湊及切分見凍結基線。由 `tests/run_hybrid_scenarios.py --split all --mode <mode> --output <file>` 使用；v1 僅供稽核。第一階段保留 E-01 至 E-03。 |
| 2 → 3–6 | `backend/chat_intent.py`、`backend/dialogue_state.py`、`backend/chat_agent.py` 的分類、合法轉移、實體範圍、session 版本與 CAS，走正式 agent HTTP 路徑。 |
| 3 → 6–8 | `backend/chat_telemetry.py`、三種 `CHATBOT_AGENT_MODE`、`tests/run_chatbot_semantic_pilot.py`。離線、Mock、真實結果各自保存。 |
| 4 → 5–7 | `backend/chat_workflow_queries.py`、`backend/chat_page_context.py`、`backend/care_workflow.py`、`backend/main.py` 的正式照護與指派驗證，使用當前入所及授權上下文。 |
| 5 → 6–8 | `backend/chat_drafts.py`、`backend/report_reversal.py`、`backend/weekly_schema.py` 的草案資料、預覽、回報、來源與歷史 schema；測試走正式 HTTP 或隔離 SQLite。 |
| 6–7 → 8 | Actions 的情境、歷史、Pilot、Dry Run、視覺和瀏覽器 Artifacts 與 E-01 起的 SHA 索引；各結果沿用其實際配置、分母與限制。 |

### 持久化及執行條件

符合 PM-01 至 PM-07。恢復依 AGENTS.md，先核對工作區、未提交修改、本機與遠端 SHA、Draft PR #4、CI 活躍狀態、日誌、Artifacts 與 Gemini 台帳。按最早可執行的未完成工作接續。失敗先讀實際日誌；外部阻礙記錄後維持其他工作。保留既有使用者修改及第一階段證據。每項重要修改、提交、推送、Run 和結果持久化至指定分支。純文件可依 repo 規則跳過 CI，最終受驗 SHA 仍須符合 F-01。

保留 `Yeargao/shelter_complete_ready` 的 `improve/chatbot-shared-migration` 與 Draft PR #4。不更動 main、不強制推送、不合併、不取消 Draft、不操作或查詢 Vercel、不接正式資料庫、不更動無關功能。不得降低凍結門檻、改用保留資料調參、虛構證據或將部分完成記為全部完成。任何檔案、提交及 Log 不得保留 API Key、GitHub Token 或其他密鑰。

[需求追蹤矩陣](stages/REQUIREMENTS_MATRIX.md) 是可定位的規格、程式與測試索引。[進度](PROGRESS.md) 是群組狀態與分母。[Checkpoint](CHECKPOINT.md) 為接續位置。[決策](DECISIONS.md)、[阻礙](BLOCKERS.md)、[測試證據](TEST_EVIDENCE.md) 保存變更依據、缺失及實際結果。

## 新計畫：2026-11-29 系統架構與使用體驗全面改善
- N1：基線 main 945d5a3；查核所有永久文件、索引、程式差異，使用既有固定版本 Graphify code-only 重建、核對來源，再以局部查詢定位。
- N2：本地優先；不完整或矛盾語意交 Gemini 解析意圖／合法功能／slots／實體線索／時間用途／否定與不確定範圍／上下文，嚴格 schema 及 Python 角色、實體、日期、業務、交易驗證。保留 189 凍結案例，新增至少 300 按語意家族切分的自然語言情境（50/30/30/30/30/30/30/30/20/20）。驗收真實 HTTP、Mock/離線、CAS、Migration、E2E、API budget，並保留逐像素與 DOM 幾何門檻，涵蓋聊天與其他頁面；不得變更前端視覺。統計 intent accuracy/macro F1、function accuracy、slot F1、entity、joint goal、temporal、task、clarification、unnecessary clarification、安全、路由、用量、成本、P50/P95，分離實驗層與缺失值。Rufus 比較句須實際定位日期錯誤根因及安全處理。
- N3：N2 獨立 commit、測試與視覺零差異通過後，兩角色以瀏覽器實測；各頁先基準後修改。保留語意色彩、業務、安全；Design System、UI/UX/IxD/HCI/IA、WCAG 2.2 AA 目標、手機點選派工與桌面拖曳；360/390/768/1024/1280/1440 寬度，截圖、幾何、無障礙、操作成本、性能及完整回歸。第三階段建立獨立視覺基準，不追溯降低第二階段門檻。
- NF：各階段獨立追蹤，Graphify 最終更新，實際 SHA/Run/log/artifact、無敏感資訊、無正式 DB、合併前核對 main、正常合併、Vercel 狀態。所有阻礙如實記錄；無法執行不得宣稱通過。

- 新計畫最新狀態：N1 DONE；N2 IN_PROGRESS（部分照護語意解析及現有 CI 通過）；詳 [N2 實作契約與新資料集驗收](stages/N2_SEMANTIC_ARCHITECTURE.md)、N-E02/N-E03。N3/NF 尚未開始，保留完整門檻，禁止以局部成功替代全面驗收。

- 2026-11-29 接續：Graphify-first 永久機制與檢索規則已建立（N-G01）；N2 新增 temporal fallback、300候選及開發集基準（N-E04/N-E05）。未凍結、未驗收120筆 validation/held_out，品質與完整功能仍不足；按最新 CHECKPOINT.md 接續，N3/NF 維持未開始。舊 PR #4/#5 與舊分支約束為歷史研究紀錄，不作本次活躍分支命令。


## Document synchronization increment
Document sync requirements and strict gate: [contract](stages/DOCUMENT_SYNC.md).

- Document sync current contract: stages/DOCUMENT_SYNC.md. Complete remaining scope, review coverage and paired workload measurement before claiming full document lifecycle acceptance; original N2/N3/NF requirements unchanged.


- Latest N2/D-E07 increment: runtime OpenAPI/function contract snapshots, stronger history/lifecycle protection, eight high-level chat registry entries with only two existing model schemas, safe pending-slot resume and bounded observation improvement. Nine workflows passed on 2e70a6fd1383fe923070b869433e510342f409a9; strict document gate remains incomplete, N2 full semantic scope and metrics/freeze/chatbot visual remain required. No changes to original acceptance thresholds.


## N3 ordering authorization (2026-11-29)
User explicitly requested direct progression to N3. Only sequence changes: N3 development may proceed while N2 remains IN_PROGRESS. Preserve old pixel evidence and fixed N2 baseline; N3 has separate responsive/interaction acceptance. NF and main merge remain blocked until both gates and strict document audit pass.


- N3-E03: implementation/scoped remote acceptance complete at 76621233; full N3 gate remains IN_PROGRESS pending manual accessibility/physical-device/user evidence; all original acceptance constraints retained. N2 IN_PROGRESS; NF NOT_STARTED; see TEST_EVIDENCE.md.
