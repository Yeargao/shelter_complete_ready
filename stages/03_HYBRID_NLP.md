# 3 Hybrid NLP 及三種 Agent 架構

研究目標：三種架構對等比較，共用實際操作與安全閘門。

輸入與輸出：逐輪語句、合法候選、模型配置 → 本地或模型判斷、拒絕／降級、可歸因遙測與同一正式操作。

前置依賴：階段 1 凍結配置、階段 2 意圖／實體／狀態、階段 5 交易防護。

## 必要功能、業務與技術規格

- **P3-01** rule_based、llm_first、hybrid 共用正式操作。混合模式本地優先，模型輸入去識別，只允許合法候選，異常、無效回覆、無權候選須安全降級。
  - 實作或規格來源：backend/chat_agent.py; backend/chat_intent.py。
  - 必要測試及核對來源：backend/test_chat_agent.py; tests/run_hybrid_scenarios.py。
- **P3-02** 分開離線、Mock、真實 Gemini；逐輪保存路由來源、實際模型嘗試、模型版本、實際輸入／輸出 Token、失敗及降級。未知值與零分開；離線成功不能推論模型效益。
  - 實作或規格來源：backend/chat_telemetry.py; tests/run_chatbot_semantic_pilot.py。
  - 必要測試及核對來源：backend/test_chat_agent.py; Semantic Pilot。

## 驗收、安全與繼承

每模式離線 CI 100%。Mock 驗證候選限制、錯誤和降級，正式門檻依第七階段。付費執行須先通過共用額度條件。

後續繼承：第七階段繼承三模式、候選守門、模型結果和逐輪用量結構。

共同限制依 [MASTER_PLAN.md](../MASTER_PLAN.md) 和 [AGENTS.md](../AGENTS.md)。現存來源界線及證據狀態見 [需求追蹤矩陣](REQUIREMENTS_MATRIX.md)。
