# 1 研究資料集與驗收架構

研究目標：凍結、可重現、依工作項目家族隔離的研究基準。

輸入與輸出：合成照護個案、角色、初始狀態、依賴、對話與預期結果 → 具版本及 SHA-256 的資料、規格與逐案 JSON。

前置依賴：第一階段既有工作及工作項目分組定義。

## 必要功能、業務與技術規格

- **P1-01** 以工作項目為家族審計 189 筆及 15 家族，含結果、角色、撤銷、交接和多輪變體。
  - 實作或規格來源：tests/scenarios/hybrid_workflow_v2.json。
  - 必要測試及核對來源：tests/hybrid_corpus.py。
- **P1-02** 每案保存初始資料、角色、任務依賴、輸入輪次、意圖、預期回應／狀態、資料庫斷言及安全條件。
  - 實作或規格來源：tests/scenarios/hybrid_workflow_v2.json。
  - 必要測試及核對來源：tests/run_hybrid_scenarios.py。
- **P1-03** 開發／驗證／保留固定 94／38／57 筆，家族 9／3／3 且無交集。開發及調參僅用開發資料，保留集依預定評估。
  - 實作或規格來源：tests/scenarios/hybrid_workflow_v2.json。
  - 必要測試及核對來源：tests/hybrid_corpus.py。
- **P1-04** 固定時鐘，各案例在獨立合成 SQLite 初始化與清理，驗證資料完整性。
  - 實作或規格來源：tests/run_hybrid_scenarios.py。
  - 必要測試及核對來源：tests/run_hybrid_scenarios.py。
- **P1-05** 檢查格式、完整性、重複、家族洩漏。
  - 實作或規格來源：tests/hybrid_corpus.py。
  - 必要測試及核對來源：tests/run_hybrid_scenarios.py。
- **P1-06** CI 停用 Gemini，三模式各 100%；正式任務成功率至少 95%，安全 100%。錯誤計入任務失敗，安全缺漏計入失敗。
  - 實作或規格來源：tests/scenarios/hybrid_acceptance_v2.json。
  - 必要測試及核對來源：tests/run_hybrid_scenarios.py。
- **P1-07** 保留既有瀏覽器、對話、照護、Migration、研究回歸。
  - 實作或規格來源：.github/workflows。
  - 必要測試及核對來源：既有六項 Actions。
- **P1-08** 保存版本、資料與協定指紋、Run ID、受驗 SHA 及結果。
  - 實作或規格來源：TEST_EVIDENCE.md。
  - 必要測試及核對來源：GitHub Actions Artifacts。
- **P1-09** 區分合成資料及獨立盲測；盲測另凍結來源、指紋與排除項。
  - 實作或規格來源：tests/scenarios/hybrid_acceptance_v2.json。
  - 必要測試及核對來源：情境 Artifact 與 Pilot Artifact。

## 驗收、安全與繼承

按 E-01 至 E-03 繼承第一階段。核對凍結檔指紋與既有證據；維持原切分與門檻。

後續繼承：後續各模式、基準版本和實驗使用同一份 v2.0；保留 v1 供稽核。

共同限制依 [MASTER_PLAN.md](../MASTER_PLAN.md) 和 [AGENTS.md](../AGENTS.md)。現存來源界線及證據狀態見 [需求追蹤矩陣](REQUIREMENTS_MATRIX.md)。
