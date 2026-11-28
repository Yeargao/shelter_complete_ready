# 8 最終完整驗收及研究報告

研究目標：原始需求逐條可稽核，最終報告只採可驗證證據。

輸入與輸出：全部規格、矩陣、原始結果、限制、受驗 SHA、Run 與 Artifacts → 持久化研究報告及 Draft PR 狀態。

前置依賴：階段 1–7 每項證據與原始來源；重查全部規格。

## 必要功能、業務與技術規格

- **F-01** 逐項對應實作、測試數與跳過、結論、SHA、Run、Artifacts。對最終程式 SHA 執行全部必要 Actions，核對 checkout SHA、日誌、資料與指紋、追蹤缺失與阻礙。
  - 實作或規格來源：MASTER_PLAN.md; stages/REQUIREMENTS_MATRIX.md; TEST_EVIDENCE.md。
  - 必要測試及核對來源：最終六項 Actions 及逐條稽核。
- **F-02** 完成含原始要求 37 項的研究報告，保留方法、資料與結果、失敗、不確定性、限制及重現指令。推送指定分支，確保 PR #4 開啟且為 Draft；尚有外部阻礙時不宣告整體完成。
  - 實作或規格來源：FINAL_REPORT.md; PROGRESS.md; CHECKPOINT.md。
  - 必要測試及核對來源：報告逐項對照與 GitHub PR metadata。

## 驗收、安全與繼承

所有必要結果需對得上最終受驗 SHA；重查全部規格，逐項連結規格、測試和證據，查核 Draft 狀態。外部受阻須載明。

後續繼承：GitHub 可恢復規格、程式、進度、驗收和研究證據。

共同限制依 [MASTER_PLAN.md](../MASTER_PLAN.md) 和 [AGENTS.md](../AGENTS.md)。現存來源界線及證據狀態見 [需求追蹤矩陣](REQUIREMENTS_MATRIX.md)。
