# 4 實際業務流程推理

研究目標：以實際入所期間和正式任務依賴為基礎解釋業務。

輸入與輸出：角色、入所事件、正式任務、指派與回報／撤銷狀態、頁面線索 → 可見的上下游、原因、合法下一步。

前置依賴：階段 2 的實體和授權；正式照護、任務與人員資料。

## 必要功能、業務與技術規格

- **P4-01** 使用當前入所期間內的真實任務圖、來源、下游、阻礙及角色交接。照護流程涵蓋健康、傷病與追蹤、疫苗、驅蟲、絕育及術後追蹤。排除跨入所失效及不可見任務。
  - 實作或規格來源：backend/chat_workflow_queries.py; backend/care_workflow.py。
  - 必要測試及核對來源：tests/test_chat_report_drafts.py; tests/test_care_workflow_dialogue.py。
- **P4-02** 頁面上下文須核對授權及實體。指派診斷共享正式資格、技能、時段、休息、工時規則並解釋原因。唯讀只能讀取業務資料，禁止生成任務或異動回報。
  - 實作或規格來源：backend/chat_page_context.py; backend/chat_agent.py; backend/main.py。
  - 必要測試及核對來源：tests/test_chat_report_drafts.py; tests/test_agent_live_api.py。

## 驗收、安全與繼承

對照實際回報、任務與正式操作 API，核對角色、入所、上下游及未授權反例。唯讀路徑的業務表異動數為零。

後續繼承：階段 5 使用同一正式資料與驗證，階段 6 使用實例驗收。

共同限制依 [MASTER_PLAN.md](../MASTER_PLAN.md) 和 [AGENTS.md](../AGENTS.md)。現存來源界線及證據狀態見 [需求追蹤矩陣](REQUIREMENTS_MATRIX.md)。
