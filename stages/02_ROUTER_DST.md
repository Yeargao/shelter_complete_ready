# 2 Intent Router、DST、Slot Filling 及 Entity Resolution

研究目標：以共享分類、對話狀態機和實體辨識維持跨輪業務正確性。

輸入與輸出：聊天訊息、登入角色、session、版本及可驗證上下文 → 逐輪意圖、槽位、澄清或回覆、版本和狀態。

前置依賴：第一階段固定案例及正式資料庫介面。

## 必要功能、業務與技術規格

- **P2-01** 八類 Intent，各入口使用一致分類，逐輪標記並檢查目標意圖。
  - 實作或規格來源：backend/chat_intent.py; backend/chat_agent.py。
  - 必要測試及核對來源：tests/test_chat_workflows.py; tests/run_hybrid_scenarios.py。
- **P2-02** 八態 DST 限制合法轉移，覆蓋澄清、草案、確認、取消、完成及失效。唯讀中斷可保留合法草案。
  - 實作或規格來源：backend/dialogue_state.py; backend/chat_agent.py。
  - 必要測試及核對來源：tests/test_chat_report_drafts.py。
- **P2-03** Entity／Slot 跨輪保留與更新，處理同名、未知、換對象、日期、缺欄位、失效及角色可見性。逐輪驗證澄清及拒絕。
  - 實作或規格來源：backend/chat_agent.py; backend/chat_drafts.py。
  - 必要測試及核對來源：tests/test_chat_report_drafts.py; tests/test_care_workflow_dialogue.py。
- **P2-04** Session 版本 CAS 在寫入時生效。並行、舊版本、未經授權及非法轉移有正反測試。
  - 實作或規格來源：backend/chat_agent.py; backend/dialogue_state.py。
  - 必要測試及核對來源：tests/test_chat_report_drafts.py。

## 驗收、安全與繼承

八類、八態及版本衝突正反例都需有證據。保持角色範圍，舊狀態與未知實體不得轉為可執行操作。整體離線案例沿用 100% 門檻。

後續繼承：第三至五階段沿用分類碼、狀態與轉移、實體範圍、session CAS。

共同限制依 [MASTER_PLAN.md](../MASTER_PLAN.md) 和 [AGENTS.md](../AGENTS.md)。現存來源界線及證據狀態見 [需求追蹤矩陣](REQUIREMENTS_MATRIX.md)。
