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
