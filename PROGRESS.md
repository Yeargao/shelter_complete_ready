# 需求與驗收進度

狀態限 `NOT_STARTED`、`IN_PROGRESS`、`IMPLEMENTED`、`TESTING`、`VERIFIED`、`FAILED`、`BLOCKED`。標為 VERIFIED 前須連結實際證據。使用同一分母分別計算已實作（IMPLEMENTED／TESTING／VERIFIED）、已驗收（VERIFIED）及受阻（BLOCKED）。FAILED 單列，修正後重新驗證。

| ID | 需求 | 狀態 | 證據 |
|---|---|---|---|
| P1-01 | 審計 189 筆的獨立家族 | VERIFIED | E-01 |
| P1-02 | 初始狀態、角色、任務依賴、對話、意圖、狀態、資料庫、安全條件 | VERIFIED | E-01 |
| P1-03 | 保留 94／38／57 且家族無交集 | VERIFIED | E-01 |
| P1-04 | 固定時鐘、逐案 SQLite 隔離 | VERIFIED | E-01 |
| P1-05 | 格式、完整性、重複、洩漏驗證 | VERIFIED | E-01 |
| P1-06 | 事前凍結驗收門檻與指標 | VERIFIED | E-01 |
| P1-07 | 保留既有回歸 | VERIFIED | E-02 |
| P1-08 | 保存版本、SHA-256、測試結果 | VERIFIED | E-01 |
| P1-09 | 區分自建與外部盲測來源 | VERIFIED | E-03 |
| PM-01 | 建立永久開發文件 | VERIFIED | E-04 |
| PM-02 | Checkpoint 欄位及實際快照 | VERIFIED | E-04 |
| PM-03 | 事件保存與遠端持久化 | IN_PROGRESS | 首次文件提交與推送待核對 |
| PM-04 | 永久恢復規則 | IMPLEMENTED | AGENTS.md |
| PM-05 | 唯一需求 ID 及證據狀態 | VERIFIED | E-04，僅涵蓋已取得規格 |
| PM-06 | 凍結資料與共用 API 台帳 | IMPLEMENTED | MASTER_PLAN.md、TEST_EVIDENCE.md |
| PM-07 | 延續原 Goal 與工作 | BLOCKED | B-01、B-02 |

已知需求共 16 項，已實作 14／16（87.50%），已驗收 12／16（75.00%），受阻 1／16（6.25%）。第二至第七階段及最終驗收的原始條文尚缺；整體需求分母及百分比未定。取得原始條文後加入各項 ID。
