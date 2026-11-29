# 測試證據與 Gemini 台帳

第一階段正式 SHA `d3498a8913564685c65322072bcc5cd29933ec1a`。

- E-01。[情境 Run 46198984738](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46198984738)，三模式各 189／189，94／38／57 各組全過。JSON 逐案記錄版本、資料與規格 SHA、Git SHA、Run ID、結果、輪次與延遲。Artifacts IDs 15284761492、15284961020、15285535109。
- E-02。[研究 Run 46198984776](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46198984776)、[Chat agent Run 46198985463](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46198985463)、[可撤銷照護 Run 46198984769](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46198984769)、[瀏覽器 Run 46198984743](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46198984743) 全數通過。歷史基準 5／189、139／189。三個乾跑各 30 次，無資料庫變更。
- E-03。[語意 Run 46198984741](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46198984741) 的 [Artifact 15285261094](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46198984741/artifacts/15285261094) 回報 `missing_key`，三模式實際 API 嘗試均 0。情境 Artifact 指明自建資料及 `independent_blind_test: false`。

## 跨 Workflow Gemini 台帳

| Workflow / Run / Attempt | 狀態與來源 | 保留嘗試 | 實際嘗試（含重試） | 實際輸入／輸出 tokens | 估算成本 |
|---|---|---:|---:|---|---|
| Hybrid acceptance / 46198984738 / 1 | 已核對 E-01，Gemini 停用 | 0 | 0 | 0／0 | 0 |
| Semantic pilot / 46198984741 / 1 | 已核對 E-03，缺金鑰 | 0 | 0 | 0／0 | 0 |

已核對列合計 0 次、0／0 tokens、成本 0。跨所有歷史 Workflow 的用量尚未盤點，總量未知；不可用已核對小計推算可用餘額。

1. 啟用前核對分支最新台帳、遺漏 Run、核准嘗試總上限與計價來源。將唯一預留識別碼、最大請求數（含重試）及預估成本寫入遠端台帳後才可觸發。可用餘額扣除已入帳用量和所有尚未對帳的保留額。
2. 啟動後填 Run ID 與 attempt。失敗、取消或超時同樣對帳。以提供者遙測或實際請求日誌加總嘗試次數及實際 tokens，保留 Artifact 連結與估價幣別、單價及日期。缺遙測標記未知並維持保留額。
3. 每次 Workflow rerun 另列 attempt，重新核對並保留上限。跨 Run 各列不得重複入帳。僅保存金鑰是否可用。

- E-04。使用本機 Python 驗證八份文件可讀取、Checkpoint 20 個欄位齊備、16 個已知需求 ID 唯一、兩份凍結 JSON 的 SHA-256 與 MASTER_PLAN.md 一致。此為文件驗證，第一階段正式程式測試仍對應 E-01 至 E-03 的 SHA。

- E-05。GitHub PR #4 確認保持 open／Draft，head 為 2ea30cf40d3008e2afd398a99b5b0dfa37d457ac。Commit API 列出八份文件，Actions 活躍狀態查詢均為 0。純文件提交使用 [skip ci]，沿用 E-01 至 E-03 的程式驗收證據。

- E-06。第二階段 FSM 快速檢查 3 項通過，涵蓋非法完成、唯讀查詢保留草案、同名實體進入 RESOLVING。首次指定錯誤的測試類別名，修正指令後通過。等待集中 CI。既有語意 Pilot 的自動 GitHub Workflow 清空 Gemini 金鑰，待共用累計限額具備後用專用實驗入口。

- E-07。63fb7041a69537883dd385b31598b2024b12e179 的 GitHub API 結論為六個成功（46200500935、46200500937、46200500914、46200500999、46200501006、46200500894）；完整逐項資料待取得。後續變更本機快速檢查同名查詢與雙 HTTP CAS 均通過。

- E-08。af7c390779b2b5d0e235ee42a0d9d49857edf31e 集中 CI 六個成功。46200884161 草案 51 項、正式 HTTP 13 項、多輪 12 項、照護 13 項、角色流程 19 項、單元 9 項；另歷史比較 13／19／12 項。46200884232 三模式各 189／189，資料及規格雜湊與第一階段相同，Artifacts 15285702182／15285702179／15284758916。其餘 Run 46200884200、46200884205、46200884261、46200884189。讀取各 Run 的 jobs/steps 查核，沒有回報 skipped/failure 步驟。Gemini 停用。

- E-09。a0733dc 之 Run 46201540370（Mock 等 agent 回歸）、46201540531、46201540356、46201540461、46201540363 結論成功。46201540358 的乾跑及歷史工作成功，視覺工作失敗。下載診斷顯示手機工作台文字邊緣 2,390 像素有差，11／12 張完全相同。第四階段新增 3 項快速檢查全數通過，等待集中 CI。

- E-10。a41d905 的 46202260359（情境）、46202260361（瀏覽器）、46202260386（語意）、46202260426（可撤銷照護）成功。46202260437 回歸九項中一項失敗，內含 38 個 SQLite 唯讀或連鎖案例。46202260373 視覺 11／12，manager-health-390 有 15 像素差異。該 Run 保存視覺 15286720642、乾跑 15286261646／15286745307／15285866834、歷史比較 15286275935／15286395689。

- E-11????? Gemini?Chat agent?Smart tools 10 ???????????????????????? 0????????????????

- E-12。`6345d22c31fcbc6b0540e8620691af0c492d0893` 五個 Actions 成功：46203022475 Agent、46203022535 情境（Artifacts 15286955827／15286476644／15285944023）、46203022446 照護、46203022453 Pilot、46203022483 瀏覽器。46203022448 研究視覺 10／12，桌面動物列表 54 像素、手機健康頁 15 像素。前輪健康頁 15 點在圓角，RGB 通道差值最多 1。核對 repo 的 16 個語意 Pilot Run，皆 attempt 1，Artifact 均為 `missing_key`，三模式均 0 嘗試。Pilot 小計 0 次、0／0 Token、USD 0；其他入口未建立全歷史對帳。

- E-13。驗證八份階段、矩陣 34 個唯一 ID、主計畫對應與凍結 SHA-256。早期原文缺口見 B-05、B-06。

- E-14。`568014ecf112d63f27ac428ce48f41cb0a0f5140` 情境 46203410168、Agent 46203410172、照護 46203410179、瀏覽器 46203410180、Pilot 46203410184 成功。研究 46203410244 五組乾跑及歷史工作通過，視覺仍為 11／12，手機健康頁差 12 像素（Artifact 15287050267）。本機用同一舊 Artifact 重現差異，確認新增診斷維持逐像素門檻。

- E-15。本機開發集 Hybrid，停用與清除 Gemini 及 Google 金鑰。第一輪暴露一個成功重新入所案例欠缺角色負測，補上員工請求被拒絕的實測後，94／94 任務、94／94 安全。本輪沒有使用驗證或保留切分調整實作，兩份凍結 JSON 無改動。

- E-16。`be342c9` 的研究 Run 46203641916 診斷 Artifact 15286327874 顯示 12 張的主內容幾何全部相同。像素 10／12，桌面工作台差 3,558 像素，桌面動物詳情差 5,557 像素，兩者差異散布全頁。這是字型或光柵差異的待驗假設。畫面使用外部 Google Fonts，改用同一工作流快取重播兩個 checkout 的成功回應。

- E-17。`270f7a2892070b7b80886184d7cf0f83c073cbaa` 的 46203792411 已下載三模式 JSON。各 189 個唯一 ID，任務及逐項安全均 189／189。Artifacts 15286837966／15286392854／15286239544。此為 Gemini 停用的情境驗收。

- E-18。46203863755 歷史兩組與視覺 job 成功，三組 Dry Run 失敗（141161921665、141161921698、141161921774）。視覺 Artifact 15286657431 保留。Dry Run 的安全欄位初始化缺陷在本機快速重現中已修復，100 筆 × 30 次、資料無異動；Windows 無 Linux RSS，該值未量測。待正式 CI。

- E-19。38ccdf6 的研究 Run 46227235994：100／1,000／10,000 三組背景負載成功，Artifacts 15296258565／15296094481／15296531349。視覺 11／12（桌面列表 54 像素，幾何全部相符），Artifact 15295579511；未抹去失敗。

- E-20。499fcd7 研究 Run 46227739902：下載核對背景三組與對應多層圖，各 30 次，所有整庫 SHA 前後相等；圖 101／1,001／10,001 節點，深度 7／10／14，直接考量 8／10／12 任務，p95 28.59／202.34／2,190.39 ms，RSS 67,884／81,148／145,784 KiB。Artifact 15296711573／15295789451／15296383825。視覺失敗 Artifact 15296453201，另追蹤。瀏覽器 46227739703 共 21 例、13 通過、8 錯誤，Artifact 15296736978。

- E-21。4e98af4 研究 46228309716 成功（視覺 12/12 及幾何，Artifact 15296537127）、情境 46228309722 三模式任務、安全皆各 189/189。下載 15297505306／15296454101／15296422941，逐輪可計分意圖 274，macro-F1 0.85519；結果、已標註 DST、Joint Goal 為 1.0。檢查開發集發現否定回報被標為 REPORT，新增反例後修正，未改 v2。瀏覽器 46228309624 17/21、錯誤 0、失敗 4（09/10/12/16）。

- E-22。對帳 25 個 GitHub 語意 Pilot Run，所有 25×3 組 log 的 provider attempts 為 0。逐 Run、attempt、受驗 SHA 見 research/gemini_pilot_history.json；其他用途的歷史供應商活動未知，尚不可標全歷史已對帳。

- E-23。9e9dfb92fe650f54aef6b415ef0c9cb25bcfad2e 六 Workflow 正式收集（46229021096／46229021143／46229021050／46229021057／46229021022／46229021225）。21 項 E2E、60 草案/Agent 庫測、34 排程、4 預算契約及兩歷史 Migration 通過；Migration 各輔以一筆正式交易、integrity ok、FK 錯誤 0。三模式各 189 任務與安全。意圖宏 F1 0.92823，已評 274 rounds（開發 131/131，未以保留集調參）；192 個有標註草案結果及 Joint Goal 全正確。Mock 三組各 189，模擬嘗試 llm_first 10、hybrid 與 rule_based 0。沒有真實 API 呼叫。

- E-24。0c70579ea6fa04266f33ea8ab62ef52a517ff663 的 Agent 46229572695、照護 46229572673、離線 46229572642、瀏覽器 46229572707、研究 46229572669、Pilot/Mock 46229572626 全成功；實際 real-gemini job skipped。瀏覽器 21／21 含原生回報，離線及 Mock 各模式 189 任務、189 安全，12 視覺完全相符，兩 Migration 一筆正式寫入且完整性正確。歷史成功數 5／139；分類欄位受 FastAPI 延遲路由 bug 影響，以後續更正後結果為準。

- E-25：a8397fb 六項集中 Workflow 全成功：Agent 46230164597（current 134 tests，歷史失敗非現行；real-gemini skipped）、照護 46230164575（34 regression）、情境 46230164618（三模式各189/189）、瀏覽器 46230164581（21/21）、研究 46230164642（12/12 pixels/geometry、兩歷史 DB 升級、三規模及複雜圖、5 預算契約）、Pilot/Mock 46230164563（三模式各189/189）。無真實 Gemini。
- E-26：Graphify 46232696901 build/publish success，來源 b57ab9ba59e53321000938a91cb71c106d50c33b，生成提交 93fdd0edf650c23e1f26306e55cf154a8fb0695e。graph hash 633d487d273c18535a4dcca35059b577acf8e2686de529b2d3148b8324007443，128 檔、1657 nodes、4115 edges；純靜態定位。b57ab9b 六項集中 Actions 46232700047、46232700055、46232700104、46232700079、46232700158、46232700053 success。

- E-27。2a195f315e8d094a92d467b019697cba1a58bd6d 六個集中 Actions 46233164186、46233164193、46233164214、46233164205、46233164188、46233164244 全成功。離線配對 job 141253413319、Mock 配對 141253425281、歷史配對 141253443448 均 success；三組各 189/189 任務及安全，Intent Macro-F1=0.9282296650717703（低於 .95），274/288 輪有意圖標註，192/288 結果及動物/任務槽位，212/288 DST。離線 0 calls，Mock llm_first 10、hybrid/rule_based 0（不可當真實費用）；真實 job skipped。六個分析單元測試成功。Graphify 46233158571 build/publish success。


## E-28：2026-11-29 同一程式 SHA 驗收快照

受驗程式：`a6ec55aa731776417fe92f188235db0c5e38db4d`。圖譜生成 commit：`3bb92c35a481306025e8c4cd19224b79b2a4d26f`（父 commit 即受驗 SHA，Git commit API 確認只有 graphify-out/ 下 11 個生成檔變更）。本次純報告更新不改程式，不冒充新 SHA 的測試。PR #4 仍 open / Draft，base `2ff70dc33014df37bafd3321f6abec5ea35f754e` 未變。

| Workflow | Run | 讀取結果 |
|---|---|---|
| Agent 回歸 | [46233643479](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643479) | success；現行 137 tests，歷史測試另列，real-gemini skipped |
| 照護逆向 | [46233643457](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643457) | success；回歸成功 |
| 離線情境 | [46233643465](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643465) | success；三模式各 189/189 任務與安全；配對分析成功 |
| 瀏覽器 | [46233643440](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643440) | success；21/21 |
| 研究驗收 | [46233643563](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643563) | success；視覺 12/12、雙歷史 Migration、六組 Dry Run、5 預算契約、歷史配對 |
| 語意／Mock | [46233643467](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643467) | success；三模式各 189/189 任務與安全；配對分析成功 |
| Graphify | [46233639114](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233639114) | success；build / publish success |

現行 Agent suite 137 = 10 + 13 + 19 + 13 + 12 + 70，歷史 baseline 的失敗／測試不混入。離線及 Mock 均同一 SHA、同一 v2，三組各 189 任務、189 安全；Intent、Outcome、Animal Slot、Task Slot macro F1 及 Joint Goal accuracy 皆為 1.0（只限已標註母體，非真實使用者準確率）。Intent 274/288、outcome/兩種 slot 各 192/288、DST 212/288 已標註。原 Intent macro F1 0.928229665 修正到 1.0，原先 0.95 門檻未降低。新增 3 項程式契約回歸，來源是 R2 與程式分析；未讀保留集逐案失誤來調參。此 v2 已重複受驗，不能當新外部盲測。資料集 SHA-256 `bcf26760a2651202423bab4a9b9e10a3ad5c6675b2ee78ef18946bb8c918a660`；protocol `94abc8e149bbafb413048e04ae2d65d5f14bb3f2d9e760ff2a3f520bc31954b4` 均不改。

| 離線模式／版本 | 任務通過 | 安全通過 | 完整案例 p50/p95 (ms) |
|---|---:|---:|---:|
| 原始 2ff70dc | 5/189 | 5/189 | 12.47 / 33.19 |
| 改善前 9d76b85 | 139/189 | 149/189 | 60.65 / 137.80 |
| 現行 rule_based | 189/189 | 189/189 | 37.56 / 57.57 |
| 現行 llm_first | 189/189 | 189/189 | 37.37 / 62.71 |
| 現行 hybrid | 189/189 | 189/189 | 48.13 / 107.82 |

歷史失敗可能提前返回，延遲不可直接歸因於最佳化。Mock LLM-first 10 次、Hybrid／Rule-based 0 次模擬呼叫；Mock LLM-first token 遙測為 null，不推算真實成本。離線均 0。真實 Gemini 未執行，不宣稱付費降幅。六組乾跑（3 個背景負載、3 個多層依賴圖），每組 30 次，前後整庫 SHA 一致；複雜圖 101／1001／10001 節點 p95 30.41／174.89／2189.30 ms，RSS 67976／81272／147368 KiB。兩歷史 DB 遷移與重啟均成功，正式回報各 1、integrity_check ok、外鍵違規 0。非聊天畫面 12 張像素差均為 0，12 張 DOM 幾何相符。瀏覽器 18 具名加 3 補充全通過。6 個統計單元測試在配對 job 通過。

### 原始產物

- [離線配對](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643465/artifacts/15299306265)、[Mock 配對](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643467/artifacts/15298658167)、[歷史配對](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643563/artifacts/15298834007)。
- [瀏覽器](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643440/artifacts/15298508500)、[視覺](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643563/artifacts/15299032561)、[100](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643563/artifacts/15298767788)、[1000](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643563/artifacts/15299166790)、[10000](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643563/artifacts/15299002734)、[Migration 2ff70dc](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643563/artifacts/15298513404)、[Migration 9d76b85](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643563/artifacts/15299007461)。
- [Graphify Artifact](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233639114/artifacts/15298219090)：129 檔、1699 節點、4195 邊，SHA-256 `31cb081e519c205caf026461b8a82ec564327e259c8280e567773472a948d3b1`，上游固定 5d962d2，無 LLM。

仍不可宣告完整原始 Goal 已全部完成：B-03 全歷史 API 用量未對帳，real-gemini skipped；B-04 外部獨立盲測未取得；B-06 最早 29 章逐字來源未恢復；B-07 v2 僅 15 家族，不符合原始 189 個獨立家族。其餘逐項尚缺的覆蓋須對原始條款核對，不得以總體 CI success 取代。未降低門檻、未更改 v2、未用付費 API、未操作 Vercel／正式 DB／main。

- N-E01（新計畫基線盤點）：GitHub Compare `a6ec55aa731776417fe92f188235db0c5e38db4d...945d5a3b35774aa838f5cf11b941126c80eaa969` 顯示 ahead 6，含原始碼修改，metadata 仍指向 a6ec55a。GitHub API 核對該歷史 SHA 六項 Run 46233643465/46233643457/46233643479/46233643467/46233643563/46233643440 均 success；此為歷史證據，不作新計畫驗收。main 945d5a3 的 Vercel combined status success；本次新程式未測，API 付費呼叫 0。

## 新計畫驗收
- N-E02：N1 Graphify 由 d4efaf007e42909a4a025a71bedecb9514cbf70c 實際重建，生成 acd3991bf21a184d6ad577b060a91e22fe837f82；129 檔、1708 節點、4215 邊。兩 SHA compare 僅生成物。已查七份局部索引及所需原始碼。N-B01 CLOSED。N2 初次程式 505bd39d77a0047ff9c8e183550eb97fed5dedc2 五項 CI success：46240198705、46240198715、46240198770、46240198709、46240198742；原189/189、安全189/189、非聊天12/12零像素及幾何一致；五項新 regression 隨75 tests通過。第二輪因 Mock 兼容修改重新驗收。
- N-E03：最新受驗程式 SHA 3800f4f6b35749123e1014d4e2adba29d0748d1e；Graphify 生成 8e53619ef27cd18041341676b75502eef679ce2d，metadata.source_sha=3800f4f6b35749123e1014d4e2adba29d0748d1e；130 檔、1725 節點、4257 邊，graph SHA256 235d178b15298843245ac8d9dc0c8ed2eab57f3ebda79c71b4eae7b4b7edfbaa。六項集中 Run 全部 completed/success：Agent 46240677885；Reversible 46240677843；Offline 46240677855；Pilot/Mock 46240677879；Research 46240677859；Browser 46240677880。real-gemini job 141276536263 skipped；無付費呼叫、歷史台帳未變。Agent current backend 11/13/19/13/12/75 tests OK，歷史比較 continue-on-error 不作現行驗收。Browser 21 tests OK（Artifact 15301857048）。非聊天 visual 12 頁、0 changed pixels、geometry_match true（Artifact 15301497870），chatbot overlay excluded；未完成聊天外觀獨立比較。Hybrid offline 189/189 task、189/189 safety、P50 48.42 ms／P95 64.19 ms（15301977617）；Hybrid Mock 189/189 task、189/189 safety、P50 39.56 ms／P95 88.47 ms（15301399480）；其他兩模式各 job success。原資料集 SHA256 bcf26760a2651202423bab4a9b9e10a3ad5c6675b2ee78ef18946bb8c918a660、protocol SHA256 94abc8e149bbafb413048e04ae2d65d5f14bb3f2d9e760ff2a3f520bc31954b4 未變；這些是既有凍結189與內部合成資料的證據，不是新增300或真實Gemini。
- 下載證據：https://github.com/Yeargao/shelter_complete_ready/actions/runs/46240677855/artifacts/15301977617 、https://github.com/Yeargao/shelter_complete_ready/actions/runs/46240677879/artifacts/15301399480 、https://github.com/Yeargao/shelter_complete_ready/actions/runs/46240677859/artifacts/15301497870 、https://github.com/Yeargao/shelter_complete_ready/actions/runs/46240677880/artifacts/15301857048

## 2026-11-29 Graphify-first + N2 接續驗收
- N-E04：受驗程式 0d1cad0a531b0b009bdbdb99c81bd7a63ac91c62；七項 PR Workflow completed/success：Agent 46243499570、Reversible 46243499573、Offline 46243499562、Pilot/Mock 46243499576、Research 46243499575、Browser 46243499565、NL candidate baseline 46243499596。real-gemini skipped（141285345633）。原 v2 offline Hybrid 189/189、safety 189/189、P50 32.77/P95 40.58 ms（15302573824）；Mock Hybrid 189/189、safety 189/189、P50 39.5/P95 114.91 ms（15303410669）。非聊天 visual 12/12 exact、changed_pixels=0、geometry_match=true（15302388307）；Browser 21/21（15303321200）；staff draft regression 79 tests，新增4項時間語意測試。舊 v2 資料不變。
- N-E05：新候選 corpus SHA256 a186aa910851a84e7b6a152d2c335f1906af50f073f4024b81467e406e5cb6c2；300筆、51語意家族、180/60/60，quota與家族分割驗證成功。候選未正式凍結，非獨立盲測。開發集180/180成功完成 HTTP 執行、execution_errors=0；71/180 case intent exact；129/235 標註輪 intent accuracy、Macro-F1 0.5970373799523251；function match 33/60 observable（coverage 60/180），不是全樣本功能正確率；0/180觀察到未確認業務寫入或不允許新草案（非全面安全驗收）；P50 16.01/P95 39.97 ms；paid API calls=0。task success/JGA/slot/entity/temporal/clarification 指標尚不可測或未完成，null 不當作成功。只執行開發集，validation/held_out 未執行、不得逐案調整。Run 46243499596 job 141285345334 Artifact 15303321087：https://github.com/Yeargao/shelter_complete_ready/actions/runs/46243499596/artifacts/15303321087。
- N-G01：Graphify latest metadata source_sha=0d1cad0a531b0b009bdbdb99c81bd7a63ac91c62，source_fingerprint=3b1b0f28d52af47d5b15a11b5cef29b806b312593e4710096440c0a25470cbf6，141白名單來源、1877 nodes、4558 edges，16 topics。graph SHA256 703f3f2320c4702aa6987a7f2f9b363a40b700e38aa7c8d27d71b026b2472fde。生成產物已實際發布，Graphify workflow build 包含7項 unittest、freshness/hash/bounded query 和 index存在檢查，publish 依賴 build；connector 只列 PR-triggered runs，push Run ID 未取得，不捏造。Compare 基線確認 graph.html 已刪除（可選 HTML 保留 Artifact）；無前端程式修改。

- D-E01: document lifecycle tests and deterministic report CI added; results not yet obtained. No new business or paid-model evidence asserted.

- D-E02: initial 119890d Document consistency Run 46247328166, job 141297298914: 6/6 unit tests pass; audit errors=0, 4 UNKNOWN managed groups, no exact duplicate candidates; two reports byte-identical. Artifact https://github.com/Yeargao/shelter_complete_ready/actions/runs/46247328166/artifacts/15303924990. Graphify Run 46247322119 build/publish success, generated 34901df3e11197f87b6ee595d4965cf50ad8f71e, source 119890d42396a9051d4aae355198ba4617f410ba, 144 sources/1932 nodes/4655 edges. New graph-aware impact and symbol validation changes require new CI. UNKNOWN groups not certified.

- D-E03: 82ee748b48313d2254d5208a3fb51ffed6a53f2a: Document consistency Run 46247615845/job 141298229991, 8/8 tests, reproducible audit, errors=0, invalid_references=[], 4 UNKNOWN, no duplicate candidates; Graphify prior_graph_only, 16 seeds, truncated=true. Artifact https://github.com/Yeargao/shelter_complete_ready/actions/runs/46247615845/artifacts/15304024448. Graphify 46247611989 success, published 6fc8c091a4d26c2af62627d4518e6f000adc1477 (144 sources, 1938 nodes, 4670 edges). All nine workflows completed success: 46247615867/872/845/829/848/832/811/842 and 46247611989 (full IDs share prefix 46247615 except Graphify). This is not N2 completion or real Gemini acceptance. New strict gate requires new CI.

- D-E04: ed044344b74005298259427d4dd62535d708b6b7 Document consistency Run 46247902692/job 141299132984 completed success; 10 tests, audit reproducible, errors=0, protected_review=[], 4 UNKNOWN, prior_graph_only; non-draft strict gate skipped as PR remains Draft. Artifact https://github.com/Yeargao/shelter_complete_ready/actions/runs/46247902692/artifacts/15304921373. Graphify generated a1ef03900aab3da8e9b5ab22c6f7cb1cd8747a93 from ed044344, 144/1946/4683. New reviewed-exception and route/summary features require new CI.

- D-E05: `ada0488922e1fe36f397e9e51c71eba0a19a04e5` all nine workflows completed success: Document 46248127667, Agent 46248127585, Reversal 46248127645, Semantic/Mock 46248127594, NL 46248127529, Offline 46248127462, Research 46248127485, Browser 46248127527, Graphify 46248120698. Document job 141299854537 12/12, two JSON and Markdown outputs byte-identical, errors=0, invalid_references=[], 4 UNKNOWN, 0 exact duplicate candidates, prior_graph_only, coverage_reviewed=false, truncated=true, strict non-draft step skipped. Artifact https://github.com/Yeargao/shelter_complete_ready/actions/runs/46248127667/artifacts/15304387757. Graphify build/publish success, source fingerprint 687e62d1de8393a134ddffb333d37506bec78edc2251067e498272699830ea17, 144 sources, 1949 nodes, 4688 edges, derived 93c21ee950cd9683dd8937a2a1d2db96fa174737, Artifact 15304317872. Offline Hybrid 189/189 tasks, 189/189 safety, P50/P95 43.38/78.38 ms, Artifact 15304472535. Non-chatbot 12/12 pixel exact and geometry matched (overlay excluded), Artifact 15304379305. Browser 21 tests, Artifact 15305067072. Real Gemini job 141299855322 skipped. NL development 180/180 executed, 0 execution errors, 71/180 intent exact, 129/235 intent, macro-F1 .5970373799523251, 33/60 observed function match, 0/180 limited unsafe observation, P50/P95 10.05/24.06 ms, paid calls 0; missing metrics null; candidate hash unchanged, validation/held-out not run. Artifact https://github.com/Yeargao/shelter_complete_ready/actions/runs/46248127529/artifacts/15304264414. Main Vercel legacy status success for 945d5a3; no new deployment. Pure documentation follow-up is not a new source acceptance run.

- D-E06: ef44d37640bad38e0ba62832027b785f8073b4e5: nine remote workflows completed success. Document 46249152801 job 141303133042; runtime/NL 46249152697 job 141303132754, runtime 7 registered paths/two functions, reproducible hash 301a92f5393a64959435c3a6ac1bc894727a43791667b86bd911bac3f4e7304d Artifact 15305138401. Graphify 46249147814 build/publish success, source fingerprint 62dd882e016ea8d68de24f2dd3faa19bd31f1101aac846fc2eefcbe6203b50f9; fresh strict audit actual exit 1, missing content and impact reviews, Artifact 15305128474. NL 180/180, 129/235 intent, 71/180 exact, macro F1 .5970373799523251, zero limited unsafe observation and paid calls. Other Runs: 46249152739, 46249152766, 46249152751, 46249152789, 46249152755, 46249152749. N2 increment requires new tests.


- N-E06: `2d9a9c71c98b400339f48c9d5744fdd95603a73c`: nine workflows completed success: Document 46249791794, Agent 46249791827, Reversal 46249791808, Semantic/Mock 46249791774, NL 46249791793, Offline 46249791871, Research 46249791772, Browser 46249791771, Graphify 46249787995. 84 draft tests; seven runtime paths/eight registered functions (artifact 15305970451), 180/180 dev executed, 138/235 intent, 80/180 exact, macro F1 .6305558910077801, function 44/71 observed, limited unsafe observation 0/180, paid calls 0 (artifact 15305940556). Graph generated 89908cc93e10533aa058983a03b39f20cdfb802d. No real-model or full N2 acceptance. Intermediate explicit-improvement patch 2881e6cf42dd8100762f22f02dabba32da746b69 failed document CI 46250348643: unterminated string literal. bb0aa71cd9b6375e93cdd712d02cc3b1aab96794 failed document CI 46250470984: unmatched parenthesis. Cause JS literal replacement expanded suffix; reapplied to clean source via callback. 8c63bfdf71df01bee31979672cadc38e6c3e3eb9 document CI 46250570935 passed, but Agent 46250570914 and Reversal 46250570922 failed because new route intercepted existing care alias. 86 draft tests passed; narrowed new route to explicit 好轉 and kept existing care alias on established path. No failure suppressed; retest N-E07.
- N-E07 / D-E07: `2e70a6fd1383fe923070b869433e510342f409a9` all nine workflows completed success: Document 46250789414, Agent 46250789424, Reversal 46250789431, Semantic/Mock 46250789437, NL 46250789422, Offline 46250789493, Research 46250789578, Browser 46250789442, Graphify 46250785186. Document job 141308322650: 16 tests, normal errors=[], artifact 15305399037. Fresh graph audit normal errors=[]; strict diagnostic exit 1: "final acceptance requires all managed documents reviewed"; "final acceptance requires changed-source and Graphify impact coverage review". Unmapped changed sources: backend/llm_service.py, tests/natural_language_corpus.py, tests/run_natural_language_candidate.py. Fresh audit artifact 15305912567. Graphify build/publish succeeded, derived 8a1ce06ec22b7cbcabb8e290ee773463f924341c, fingerprint e149da82fd930a3e2b82142ec6f07fcb64c37d82ca00d0d4a74b0073d6cfbf07, 145/1980/4765, graph artifact 15306072144. Agent job 141308322884: 86 staff draft tests; real-gemini job 141308323646 skipped. Browser job 141308322991: 21 tests, artifact 15306206006. Research visual job 141308323098: 12/12 exact, changed pixels 0, geometry matched, chatbot overlay excluded, artifact 15305806997. Offline Hybrid job 141308323022: 189/189 task, 189/189 safety, P50/P95 31.95/56.41 ms, artifact 15306311187. Mock Hybrid job 141308323013: 189/189 task/safety, P50/P95 43.52/67.13 ms, artifact 15306160971. NL job 141308322944: runtime artifact 15305537280; dev artifact 15306131895; 180/180 executed, errors 0, case intent exact 81/180, intent correct 139/235, macro-F1 .6320690837628397, function 44/71 observable (71/180 coverage), unsafe observed 0/180 (limited unconfirmed-write/unauthorized draft check), P50/P95 11.03/26.6 ms, paid calls 0. Topic-switch 10/25 vs initial 5/25; temporal 16/25 vs 13/25; implicit 5/25 unchanged. All missing N2 task/JGA/slot/entity/temporal/clarification metrics null; no validation/held-out candidate execution, no corpus changes. N2 incomplete, N3/NF not started; main unchanged, no Vercel deployment. Documentation-only follow-up is not a new source acceptance run.

- N3-E01 interim: explicit early N3 start authorized 2026-11-29, N2 still IN_PROGRESS, NF NOT_STARTED. Baseline harness commit 02a01e74c65f4598127207fb3999d91ef98de2e2; nine original workflows completed success, independent six-width baseline run 46253868922 in_progress. N3-01 source 1b580ba345450a3739a67883a9d61890ff74955a, actual status snapshot: Document consistency 46254283235: success; Hybrid workflow scenario acceptance 46254283224: success; Reversible care workflow regression 46254283187: success; Chatbot natural-language development baseline 46254283322: success; N3 responsive UX 46254283195: in_progress; Chatbot research validation 46254283203: in_progress; Chatbot semantic router pilot 46254283226: success; Chat agent regression 46254283216: success; Chatbot isolated browser acceptance 46254283219: success; Graphify code index 46254277366: success. Graphify generated fb887dab4a0de545e8f324204aa447938749e471 with source fingerprint 7dea78c83715335b8c0ccbd4d48bf9b94f22b3786cdfc9999990338855571ed7. No unobserved screenshots or browser acceptance claimed; no production DB, paid API, main merge or deployment. Historical N2 pixel check remains unmodified and is not N3 certification.

- N3-E01 verification completed: all 10 GitHub Actions workflows succeeded at 1b580ba345450a3739a67883a9d61890ff74955a. Browser acceptance 46254283219, job 141319266820: both new N3 interaction tests passed; 23 total tests, 38.232s, OK; artifact 15307920072. Responsive UX 46254283195, job 141319266641: 48 baseline and 48 candidate captures, widths 360/390/768/1024/1280/1440, document_overflow=0 and main_overflow=0 for both; artifact 15307586655. Research validation 46254283203 success. N3-01 verified for the scoped interaction and viewport tests; broad per-page review, visual differences, WCAG AA, performance, and complete N3 acceptance remain incomplete. N2 IN_PROGRESS, NF NOT_STARTED. No main merge or deployment.

- N3-E02: actual source 2d60d32822f79683b3ae39b88d3644a79c664b83; 10/10 workflows succeeded at snapshot. Document consistency 46256398517: success; Reversible care workflow regression 46256398436: success; Chatbot natural-language development baseline 46256398514: success; Hybrid workflow scenario acceptance 46256398570: success; Chatbot semantic router pilot 46256398453: success; Chat agent regression 46256398498: success; Chatbot research validation 46256398520: success; Chatbot isolated browser acceptance 46256398638: success; N3 responsive UX 46256398476: success; Graphify code index 46256392197: success. Graphify derived 69bd105912afbce0a7da21b2c4efcbbf604b89d8, source fingerprint 602e8cc67573562db9b78dfe50f79091975e7f15fc527f3f8d8f6929c98ade27; 148 files/2034 nodes/4843 edges. Browser job 141325873407: 25/25 passed, both new role navigation and filter/exit cancellation tests OK; artifact 15307164808. Frozen Hybrid offline job 141325873282 and mock 141325872678: both 189/189 task acceptance. Document job 141325873641: 17 tests, errors=[]; draft only. Historical N2 fixed visual replay job 141325873152: 12/12 exact (fixed 2e70a6f source, NOT current N3 candidate). N3 paired responsive run 46256398476 job 141325872713 status=completed, conclusion=success; expected 78 pairs, not yet verified from logs. Selected CSS contrast calculation on white: #728295 3.93, #8797a8 2.99, #526579 6.01. Full WCAG and user studies not certified. N2 remains unverified; NF NOT_STARTED; no main merge/deploy or paid calls. Graphify-first design-system and navigation indexes and bounded source reads; aggregate retrieval tokens/time unavailable. Next: collect final paired evidence; accessibility audit, chatbot UX and remaining per-page acceptance.
