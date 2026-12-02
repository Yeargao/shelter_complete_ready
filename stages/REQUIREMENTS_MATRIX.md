# 原始需求追蹤矩陣

ID 沿用進度文件中的 27 個研究群組及 7 個持久化管理群組。群組代表目前可恢復的需求。原始 29 章逐字來源仍未取得；18 項 E2E 與 37 項報告條文已由剩餘規格恢復。以下舊表為歷史快照；現行逐項證據更新見文末 E-28，不以舊狀態判定目前進度。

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

## 剩餘規格逐項查核

來源為 [完整剩餘規格](../SHELTER_REMAINING_REQUIREMENTS.md)。下表狀態表示整條要求，部分實作不列為 VERIFIED。最終結論須以同一最終程式 SHA 查核。既有群組則保留歷史狀態與證據。

| ID | 實作／資料 | 測試及當前證據 | 狀態／缺失 |
|---|---|---|---|
| R2-01 | chat_intent、chat_agent、shelter_chat | E-08、46228309722 三模式各 189 | TESTING，入口事件統一及八類逐輪覆核 |
| R2-02 | dialogue_state、chat_agent | E-08 的草案套件與轉移、重新登入、唯讀插入 | TESTING，完整非法轉移及頁面覆核 |
| R2-03 | chat_agent、chat_page_context、chat_drafts | 同名、角色、短回答與 CAS HTTP；候選序號補兩例 | TESTING |
| R2-04 | chat_agent、chat_drafts | 真雙 HTTP CAS、並行確認取消、舊版本 | TESTING，最終 SHA 待驗 |
| R3-01 | chat_agent、care_dialogue、shelter_chat、llm_service | 三離線模式與 provider Mock 分列 | TESTING，正式模式受阻 |
| R3-02 | care_dialogue、chat_intent | 既有模式分支及 mock；候選、語用、原因待逐類對齊 | TESTING |
| R3-03 | care_dialogue、llm_service、chat_telemetry | 合法候選、假 transport、錯誤降級及去識別 | TESTING，完整 mock 降級覆核 |
| R3-04 | chat_telemetry、scenario runner、analyze_chatbot_experiment | 46228309722 逐輪報告；標籤與實際未知保留 | TESTING，真實層受阻 |
| R4-01 | task_instance_graph、chat_workflow_queries | 實際邊、禁止跨角色與跨入所；E-20 圖基準 | TESTING |
| R4-02 | weekly_schedule、chat_agent、chat_workflow_queries | 共用指派 HTTP、查詢快照 | TESTING，多重阻礙覆核 |
| R4-03 | chat_page_context、chat_workflow_queries、正式指派 | E2E-09、10、16 待重測 | TESTING |
| R4-04 | care_workflow、weekly_schedule、scenario runner | E-17 安全與任務、角色整合及 E2E | TESTING |
| R5-01 | chat_drafts、chat_agent | 草案同步 CAS、錯誤回滾、過期與會話 | TESTING |
| R5-02 | report_reversal、weekly_schedule | 正式預覽、失效及並行一次效應；E-20 無業務寫入 | TESTING |
| R5-03 | report_reversal | E-20 多來源與已完成保留；正式撤回與更正 | TESTING |
| R5-04 | tests/test_chat_report_drafts.py | 真並行 HTTP、多角色、過期及拒絕 | TESTING，全部錯誤條件待核對 |
| R5-05 | weekly_schema、test_historical_agent_upgrade.py | 既有原子 Migration；新兩歷史 SHA 真 API 等待 CI | TESTING |
| R6-01 | 六個 Actions、凍結 runner | 46228309722 離線；外部獨立資料待提供 | TESTING，外部泛化受阻 |
| R6-02 | tests/test_chatbot_browser_acceptance.py | 46228309624 17／21；E2E-09／10／12／16 失敗；視覺 46228309716 通過 | TESTING，四項修正待重驗 |
| R6-03 | tests/benchmark_reversal_preview.py | E-20 同一 SHA 六份各 30 次、整庫 SHA 不變 | VERIFIED at 499fcd7，最終重驗 |
| R7-01 | run_hybrid_scenarios、研究 workflow | 三歷史版本／三架構分列，E-17、E-20；配對 | TESTING，真實層受阻 |
| R7-02 | analyze_chatbot_experiment、逐輪原始報表 | 46228309722；逐輪標籤覆蓋、完整不確定性、可用率待核對 | TESTING |
| R7-03 | research/gemini_budget.json、研究 runner、受控 workflow | 46227739902 預算契約；本機拒絕非受控執行 | BLOCKED，歷史與可用資源未對帳 |
| F-01 | scripts/run_chatbot_research.ps1 | 會核對六個 Run 與 Artifacts，最終 SHA 尚未驗收 | IN_PROGRESS |
| F-02 | FINAL_REPORT.md | 37 項已建，最終證據待補 | IN_PROGRESS |

E2E 逐項真實結果以 [第二輪 log](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46228309624) 為準。E2E-01–08、11、13–15、17–18 與補充修正、重新入所、既有兩角色案例成功；09、10、12、16 未通過該輪。


## E-28 現行需求更新（受驗 a6ec55a）
所有證據連結見 [TEST_EVIDENCE E-28](../TEST_EVIDENCE.md)。完整條文仍有 B-06 缺口；凡有未覆核分項，不把整條需求標成 VERIFIED。

| ID | 現行證據／狀態 |
|---|---|
| P1-01 | BLOCKED：189 獨立家族要求未達；15 家族 189 案例審計保留 |
| P1-03 | VERIFIED：94/38/57 現行 15 家族無交集；不是 189 個獨立家族 |
| R2-01～04 | 現行 Agent 137 與 3 組情境成功；Macro-F1 1.0（274/288 標註），新 3 例覆蓋操作教學與唯讀插入；TESTING（完整逐輪標籤及各原始條文待覆核） |
| R3-01～04 | 離線及 Mock 各 3×189 成功、逐輪遙測及配對統計；真實 API 受阻，TESTING |
| R4-01～04 | 實例圖／指派／角色／交接、E2E、情境現行成功；TESTING（完整逐條覆蓋待核） |
| R5-01～04 | CAS、草案、逆向與並行 HTTP 現行回歸成功；TESTING（所有原始負例待核） |
| R5-05 | 現行兩固定歷史 SHA 升級、重啟、正式交易、integrity 與 FK 驗證通過；TESTING（未聲稱每個可能歷史 schema） |
| R6-01 | 三模式各 189/189 安全及任務；TESTING（外部盲測受阻） |
| R6-02 | VERIFIED：現行 21/21（18+3），非 chatbot 視覺 12/12 完全相同且幾何相符 |
| R6-03 | VERIFIED：六組各 30，整庫 hash 不變，完整效能產物 |
| R7-01 | TESTING：三架構離線/Mock 和兩固定歷史基線配對完成，真實層未執行 |
| R7-02 | TESTING：同 SHA 逐輪、覆蓋、安全及配對統計；現行已標註門檻達成，真實成本／外部泛化未測 |
| R7-03 | BLOCKED：B-03；五個預算契約通過，不等於供應商實驗 |
| P7-04 | BLOCKED：B-04 |
| F-01 | IN_PROGRESS：同一程式 SHA 六項 Actions 及產物已保存；原始條款與真實實驗缺口仍開放 |
| F-02 | IN_PROGRESS：37 節報告和重現命令已更新，保留未實測限制 |
| PM-04/05/06/07 | 已保存持久化索引、快照及台帳；原始 29 章／歷史對帳仍缺，不改成全部 VERIFIED |



## 2026-12-03 — 四大核心架構增量（Draft PR #16）

來源：使用者提供《Shelter AI：四大核心架構改善執行規格》；基準 main `e204bed72d4729ed1b3a18a987824302b275f6ec`，12/12 push workflows success。以下是本次新增範圍的候選與缺口，不取代既有研究驗收矩陣。

| ID | 既有服務及重用方式 | 本次變更／尚缺實作 | 驗證及接受狀態 |
|---|---|---|---|
| S-A | consistency_audit、stay_scope、care_workflow、weekly_schedule | 尚缺統一 rule ID、嚴重度、跨服務驗證及 dirty-scope 對照 | NOT STARTED（新需求）；既有保護保留 |
| S-B | report_amendment 影響預覽、weekly_schedule revision apply | 新增排程預覽業務 snapshot／並行套用測試；其他高風險操作共用預覽尚缺 | PARTIAL，test_weekly_schedule，未取得新測試結果 |
| S-C | 既有隔離 SQLite、CAS、recovery 回歸 | 新增雙 HTTP 套用 barrier、重複拒絕與業務資料核對；完整狀態模型、縮減反例及故障注入待做 | PARTIAL，未取得新測試結果 |
| G-A | task_instance_graph、dependency_policy、task_journal、stay_scope | current_edges 追加報告、入所、實例 ID 與 causal/existence_support 類型；尚缺跨領域資源衝突、授權查詢與完整標註 | PARTIAL，test_recovery_v3 新測試，未取得結果 |
| H-A | chat_agent、chat_semantic、dialogue_state、chat_drafts | 既有有限拆句不等於有依賴的型別計畫；待建立具版本及授權的有限步驟驗證／執行 | NOT STARTED（新需求） |
| H-C | chat_telemetry、既有 handler provenance | 回傳 request-local decision_trace，保留 unknown，不複製 prompts、實體 ID、敏感參數；交易確認端點／失敗事件／稽核關聯待補 | PARTIAL，test_chat_report_drafts 新測試，未取得結果 |
| H-D | dialogue_state、chat_drafts、chat_semantic | 尚缺信任層級契約、分步澄清、獨立凍結語意家族與配對評估 | NOT STARTED（新需求） |
| O-A | weekly_schedule.solve、main.allocate | priority-0 coverage 置於 assigned quarters 前，更新 seed score 比較，保留其他目標順序及硬限制；日排程高階優先層級為既有政策依據 | PARTIAL，四小時反例 HTTP 測試未取得結果；尚缺改善前後實際 solver objective、限時／整數與資源不足評估 |
| O-B | weekly_schedule 預覽、G-A 既有實例圖 | 尚缺受影響集合、局部 CP-SAT、外部指派凍結與全域 fallback | NOT STARTED（新需求） |
| O-D | weekly_schedule 時長與照護歷史 | 尚缺可靠實際工時來源、保守估計、情境評估及固定種子 | NOT STARTED（新需求） |

截至 source `f5e69fd9d5042130c753c774f302865470ca8e0a`，三個 runtime 檔及三個既有測試檔修改；四個新增測試尚無成功執行證據。所有十項新需求仍未達完整驗收，無新獨立研究指標。未改 UI、schema、原始資料及歷史門檻；未授權新 PR production release。候選 API 追加欄位及週排程優先順序需完成回歸再發布。另見 CHECKPOINT、BLOCKERS、PROGRESS。
