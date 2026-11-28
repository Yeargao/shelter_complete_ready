# 原始需求追蹤矩陣

ID 沿用進度文件中的 27 個研究群組及 7 個持久化管理群組。群組代表目前可恢復的需求。完整舊對話原文、18 項逐條 E2E 及 37 項報告列表未找到，對應缺失見 BLOCKERS.md。狀態是 6345d22 稽核快照，持續狀態見 PROGRESS.md。

| ID | 階段規格 | 實作／來源 | 測試 | 狀態 | 驗收證據 |
|---|---|---|---|---|---|
| P1-01 | [01_DATASET](01_DATASET.md#必要功能業務與技術規格) | tests/scenarios/hybrid_workflow_v2.json | tests/hybrid_corpus.py | VERIFIED | E-01 |
| P1-02 | [01_DATASET](01_DATASET.md#必要功能業務與技術規格) | tests/scenarios/hybrid_workflow_v2.json | tests/run_hybrid_scenarios.py | VERIFIED | E-01 |
| P1-03 | [01_DATASET](01_DATASET.md#必要功能業務與技術規格) | tests/scenarios/hybrid_workflow_v2.json | tests/hybrid_corpus.py | VERIFIED | E-01 |
| P1-04 | [01_DATASET](01_DATASET.md#必要功能業務與技術規格) | tests/run_hybrid_scenarios.py | tests/run_hybrid_scenarios.py | VERIFIED | E-01 |
| P1-05 | [01_DATASET](01_DATASET.md#必要功能業務與技術規格) | tests/hybrid_corpus.py | tests/run_hybrid_scenarios.py | VERIFIED | E-01 |
| P1-06 | [01_DATASET](01_DATASET.md#必要功能業務與技術規格) | tests/scenarios/hybrid_acceptance_v2.json | tests/run_hybrid_scenarios.py | VERIFIED | E-01 |
| P1-07 | [01_DATASET](01_DATASET.md#必要功能業務與技術規格) | .github/workflows | 既有六項 Actions | VERIFIED | E-02 |
| P1-08 | [01_DATASET](01_DATASET.md#必要功能業務與技術規格) | TEST_EVIDENCE.md | GitHub Actions Artifacts | VERIFIED | E-01 |
| P1-09 | [01_DATASET](01_DATASET.md#必要功能業務與技術規格) | tests/scenarios/hybrid_acceptance_v2.json | 情境 Artifact 與 Pilot Artifact | VERIFIED | E-03 |
| P2-01 | [02_ROUTER_DST](02_ROUTER_DST.md#必要功能業務與技術規格) | backend/chat_intent.py; backend/chat_agent.py | tests/test_chat_workflows.py; tests/run_hybrid_scenarios.py | VERIFIED | E-08 |
| P2-02 | [02_ROUTER_DST](02_ROUTER_DST.md#必要功能業務與技術規格) | backend/dialogue_state.py; backend/chat_agent.py | tests/test_chat_report_drafts.py | VERIFIED | E-08 |
| P2-03 | [02_ROUTER_DST](02_ROUTER_DST.md#必要功能業務與技術規格) | backend/chat_agent.py; backend/chat_drafts.py | tests/test_chat_report_drafts.py; tests/test_care_workflow_dialogue.py | TESTING | E-08、E-11 部分 |
| P2-04 | [02_ROUTER_DST](02_ROUTER_DST.md#必要功能業務與技術規格) | backend/chat_agent.py; backend/dialogue_state.py | tests/test_chat_report_drafts.py | VERIFIED | E-08 |
| P3-01 | [03_HYBRID_NLP](03_HYBRID_NLP.md#必要功能業務與技術規格) | backend/chat_agent.py; backend/chat_intent.py | backend/test_chat_agent.py; tests/run_hybrid_scenarios.py | TESTING | E-08、E-11、E-12 部分 |
| P3-02 | [03_HYBRID_NLP](03_HYBRID_NLP.md#必要功能業務與技術規格) | backend/chat_telemetry.py; tests/run_chatbot_semantic_pilot.py | backend/test_chat_agent.py; Semantic Pilot | TESTING | E-09、E-12；真實模式待測 |
| P4-01 | [04_WORKFLOW](04_WORKFLOW.md#必要功能業務與技術規格) | backend/chat_workflow_queries.py; backend/care_workflow.py | tests/test_chat_report_drafts.py; tests/test_care_workflow_dialogue.py | TESTING | E-10、E-11、E-12 部分 |
| P4-02 | [04_WORKFLOW](04_WORKFLOW.md#必要功能業務與技術規格) | backend/chat_page_context.py; backend/chat_agent.py; backend/main.py | tests/test_chat_report_drafts.py; tests/test_agent_live_api.py | TESTING | E-10、E-11、E-12 部分 |
| P5-01 | [05_TRANSACTION](05_TRANSACTION.md#必要功能業務與技術規格) | backend/chat_drafts.py; backend/report_reversal.py; backend/chat_agent.py | tests/test_chat_report_drafts.py; tests/test_agent_live_api.py | TESTING | E-11、E-12 部分 |
| P5-02 | [05_TRANSACTION](05_TRANSACTION.md#必要功能業務與技術規格) | backend/weekly_schema.py; backend/chat_agent.py | backend/test_chat_agent.py; tests/run_hybrid_scenarios.py | TESTING | E-11、E-12 部分 |
| P6-01 | [06_SYSTEM_TEST](06_SYSTEM_TEST.md#必要功能業務與技術規格) | tests/run_hybrid_scenarios.py; tests/test_chatbot_visual_regression.py | tests/test_chatbot_browser_acceptance.py; tests/test_agent_live_api.py | TESTING | E-10、E-12；18 項逐條缺失 B-05 |
| P6-02 | [06_SYSTEM_TEST](06_SYSTEM_TEST.md#必要功能業務與技術規格) | tests/benchmark_reversal_preview.py | Chatbot research validation dry-run matrix | TESTING | E-02、E-10、E-12 部分 |
| P7-01 | [07_EXPERIMENT](07_EXPERIMENT.md#必要功能業務與技術規格) | tests/run_hybrid_scenarios.py; .github/workflows/chatbot-research-validation.yml | 歷史基準與情境矩陣 | TESTING | E-02、E-10、E-12 離線部分 |
| P7-02 | [07_EXPERIMENT](07_EXPERIMENT.md#必要功能業務與技術規格) | tests/scenarios/hybrid_acceptance_v2.json; FINAL_REPORT.md | 逐案資料與固定指標計算 | IN_PROGRESS | 現有報表僅部分指標 |
| P7-03 | [07_EXPERIMENT](07_EXPERIMENT.md#必要功能業務與技術規格) | TEST_EVIDENCE.md; backend/chat_telemetry.py | 跨 Run 對帳與限額、真實 Gemini | BLOCKED | B-03；限額實作仍可進行 |
| P7-04 | [07_EXPERIMENT](07_EXPERIMENT.md#必要功能業務與技術規格) | tests/scenarios/hybrid_acceptance_v2.json | 獨立盲測 Artifact | BLOCKED | B-04 |
| F-01 | [08_FINAL_VALIDATION](08_FINAL_VALIDATION.md#必要功能業務與技術規格) | MASTER_PLAN.md; stages/REQUIREMENTS_MATRIX.md; TEST_EVIDENCE.md | 最終六項 Actions 及逐條稽核 | IN_PROGRESS | 目前只是中間 SHA |
| F-02 | [08_FINAL_VALIDATION](08_FINAL_VALIDATION.md#必要功能業務與技術規格) | FINAL_REPORT.md; PROGRESS.md; CHECKPOINT.md | 報告逐項對照與 GitHub PR metadata | IN_PROGRESS | 37 項逐條缺失 B-06 |
| PM-01 | [跨階段管理](../MASTER_PLAN.md) | AGENTS.md、MASTER_PLAN.md、PROGRESS.md、CHECKPOINT.md、DECISIONS.md、BLOCKERS.md、TEST_EVIDENCE.md | 七份永久開發文件並檢查用途 | VERIFIED | E-04 |
| PM-02 | [跨階段管理](../MASTER_PLAN.md) | CHECKPOINT.md | Checkpoint 保存實際位置、修改、Git、Run、阻礙及下一步 | VERIFIED | E-04、E-12 |
| PM-03 | [跨階段管理](../MASTER_PLAN.md) | AGENTS.md、CHECKPOINT.md | 重要修改、提交、推送、CI 結果與換階段即保存至 Git | VERIFIED | E-05、E-12 |
| PM-04 | [跨階段管理](../MASTER_PLAN.md) | AGENTS.md、MASTER_PLAN.md | 先讀核心恢復檔，按當前階段讀分規格及依賴；最終全量查核 | IN_PROGRESS | E-13 |
| PM-05 | [跨階段管理](../MASTER_PLAN.md) | stages/、MASTER_PLAN.md、BLOCKERS.md | 獨立階段規格、原始需求、依賴及證據矩陣，找不到的原文明列缺失 | IN_PROGRESS | E-13 |
| PM-06 | [跨階段管理](../MASTER_PLAN.md) | MASTER_PLAN.md、TEST_EVIDENCE.md | 凍結資料及跨 Run 台帳，保護密鑰、預算與資料 | IN_PROGRESS | E-01、E-12；原子額度仍待驗 |
| PM-07 | [跨階段管理](../MASTER_PLAN.md) | CHECKPOINT.md、PROGRESS.md | 接續原 Goal、從最早可做的未完成項自主推進，保留指定分支與 Draft | IN_PROGRESS | E-12；進行中 |
