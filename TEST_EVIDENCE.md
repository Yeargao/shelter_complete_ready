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
