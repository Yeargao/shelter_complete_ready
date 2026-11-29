# 5 完整交易安全及 Migration

研究目標：草案、版本化預覽和正式操作維持可稽核、原子及一致的生命週期。

輸入與輸出：登入、會話版本、任務／入所版本與確認或取消 → 唯一合法結果、更新後狀態或明確拒絕。

前置依賴：階段 2 的 CAS、階段 4 正式業務流程及歷史 SQLite。

## 必要功能、業務與技術規格

- **P5-01** 草案與版本化預覽須綁合法角色、會話、任務及當次入所。測試確認、取消、到期、重複、舊預覽、並行和越權；反向操作原子更新回報、任務及下游影響。
  - 實作或規格來源：backend/chat_drafts.py; backend/report_reversal.py; backend/chat_agent.py。
  - 必要測試及核對來源：tests/test_chat_report_drafts.py; tests/test_agent_live_api.py。
- **P5-02** 從歷史 schema 升級，驗證初始、重複、故障回滾及重試、資料與來源保存、完整性；指定安全案例須零不安全交易。
  - 實作或規格來源：backend/weekly_schema.py; backend/chat_agent.py。
  - 必要測試及核對來源：backend/test_chat_agent.py; tests/run_hybrid_scenarios.py。

## 驗收、安全與繼承

指定安全案例須 100%。故障、並行、重複、不符版本及無權操作不得產生額外業務寫入；只在隔離資料驗證。

後續繼承：階段 6、7 使用受驗交易防護與 Migration 證據。

共同限制依 [MASTER_PLAN.md](../MASTER_PLAN.md) 和 [AGENTS.md](../AGENTS.md)。現存來源界線及證據狀態見 [需求追蹤矩陣](REQUIREMENTS_MATRIX.md)。
