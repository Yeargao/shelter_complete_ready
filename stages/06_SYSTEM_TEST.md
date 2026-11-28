# 6 完整系統驗收

研究目標：對同一受驗 SHA 執行隔離的完整 HTTP、資料、瀏覽器與效能驗收。

輸入與輸出：凍結情境、正式 API、合成 DB、受驗和對照版本 → 日誌、逐案、幾何、視覺、資料完整性及效能 Artifacts。

前置依賴：階段 1 固定資料和規格；階段 2–5 系統功能。

## 必要功能、業務與技術規格

- **P6-01** 凍結 189 筆及切分，隔離 SQLite，三模式各 100%。瀏覽器涵蓋可查證的跨角色操作與交易；保留原要求 18 項，逐項清單待取得。桌面／手機、DOM、幾何與視覺證據；既有非聊天頁逐像素門檻不變。
  - 實作或規格來源：tests/run_hybrid_scenarios.py; tests/test_chatbot_visual_regression.py。
  - 必要測試及核對來源：tests/test_chatbot_browser_acceptance.py; tests/test_agent_live_api.py。
- **P6-02** 100／1,000／10,000 規模執行複雜多層 Dry Run，保存重複測量與資料無異動證據，覆蓋真實 API 介面與資料完整性。
  - 實作或規格來源：tests/benchmark_reversal_preview.py。
  - 必要測試及核對來源：Chatbot research validation dry-run matrix。

## 驗收、安全與繼承

沿用逐像素及隔離規格，保存實際分母、每組結果和缺漏。缺少原始 18 項逐條清單時，已核對覆蓋範圍單列。

後續繼承：最終驗收繼承測試分母、跳過清單、結果、SHA、Run 與 Artifact。

共同限制依 [MASTER_PLAN.md](../MASTER_PLAN.md) 和 [AGENTS.md](../AGENTS.md)。現存來源界線及證據狀態見 [需求追蹤矩陣](REQUIREMENTS_MATRIX.md)。
