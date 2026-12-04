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

原始十項執行規格與基準 main e204bed72d4729ed1b3a18a987824302b275f6ec；既有歷史矩陣不變。以下均為 PARTIAL，沒有整條 VERIFIED。

| ID | 已完成候選／證據 | 尚缺整條驗收 |
|---|---|---|
| S-A | 120-step 原模型及 4 seeds/720 次獨立健康 review oracle 全一致、12 個 ID、1245 次增量實體檢查；c92abd89 care 通過 | 全跨服務交易規則、各入口/嚴重度/dirty-scope 對照 |
| S-B | 更正、排程、指派、入離所、班表、直接回報與管理者行政更正候選 preview；476ebb0d 新行政更正 HTTP 回歸通過 | 所有操作的完整影響契約、跨操作篡改/並行/故障 diff |
| S-C | 雙 HTTP barrier、snapshot、120-step state reference、既有 recovery/care rollback regression 通過中間 SHA | 全流程生成、可縮減反例、規則覆蓋與完整指標 |
| G-A | 原 typed projection、版本/來源、雙方向角色隔離；3be77581 修正重疊節點 metadata 並通過 HTTP regression | 完整跨域上下游、獨立 gold labels 與 Precision/Recall、未知率 |
| H-A | bounded 兩步 typed read plan，授權服務結果傳遞，未知依賴 fail-closed；既有 Registry/DST/草案，chat CI 成功 | 完整計畫/失敗/跨步寫入語意及配對評估 |
| H-C | 原遙測 + request-local trace、SHA256 receipt reference、確認/拒絕/重複、保留原 HTTPException；chat CI 成功 | 完整規則/依賴/交易事件關聯、角色抽樣、覆蓋與額外成本 |
| H-D | 具來源的 task 澄清、明確 subject/備註隔離、原 DST/授權；chat CI 成功 | 完整 slot 信任層級與獨立家族切分凍結、paired metrics |
| O-A | 原 CP-SAT priority 反例，舊預設保留；c92abd89 六 primary + 六 soft vector、phase incumbent/bound/gap；配對案例兩策略 OPTIMAL，care CI 通過 | 核准政策、各規模與超時/不可行評估 |
| O-B | 局部 affected closure、固定邊界、fallback、revision；c92abd89 真 local 56.82 ms vs global 140.03 ms，另一例 fallback 106.95 ms vs 105.70 ms，同案例品質 | 多尺度、多分布配對與擴張/跨窗/品質驗證 |
| O-D | 固定種子 synthetic 100+100、quantile/minimum/fallback、隔離 solver reservation 測試成功 | 真實來源與可信工時缺失；多情境 paired simulation、實際覆蓋/逾期/衝突/利用率等指標 |

Source 476ebb0d1881cc22d72ae802c0d94986672f6a94; exact-source care and chat regression passed, other gates see TEST_EVIDENCE. Index publication blocked by real review receipt requirements. No new frozen corpus edits, paid calls, production release, schema rewrites or UI layout changes.


## 2026-12-03 — PR #16 natural-language schedule and shelter knowledge

User added two requirements; existing ten remain unchanged. All 12 are PARTIAL, zero full-scope VERIFIED. New rows are provisional acceptance scope, not final research results.

| ID | Current candidate / evidence | Remaining acceptance |
|---|---|---|
| O-E | Local grammar with explicit date/scope/priority; registered preview; existing CP-SAT and resource-page confirmation; auth/session/expiry/revision binding, server cancellation, clear/publication race and exact-population tests; 39c5a154 care 65 passed, 3ee423c5 browser 33 passed | Independent language/event families, wider multi-constraint semantics, paired quality/latency across workloads, all exact-head gates, policy/review |
| H-E | Current rule/guidance sources only; role scope, conditional answers, unknown rejection, actual passage/source SHA256 receipt; eeddb3c8 and 3ee423c5 current chat/browser successful | Approved additional knowledge sources if required, independent relevance/citation/abstention/role gold evaluation, all exact-head gates and actual review |

Source 39c5a154a0dbbb6e24711d55bc75292c28274c89: care workflow regression succeeded (65 weekly HTTP/real-solver tests, 260 tests across nine suites); current source CI: N3 responsive UX: in_progress (46971031820); Document consistency: failure (46971031735); Amendment operational acceptance: success (46971031966); Reversible care workflow regression: success (46971032444); Chatbot semantic router pilot: success (46971031806); Chatbot research validation: in_progress (46971032486); Chat agent regression: success (46971032442); Graphify code index: failure (46971032410); Vercel deployment gate: success (46971032382); Hybrid workflow scenario acceptance: success (46971032034); Chatbot isolated browser acceptance: success (46971031898); Chatbot natural-language development baseline: success (46971032451). Previous eeddb3c8 all 12 workflows ended 10 success / 2 failed (document and Graphify); 3ee423c5 care, chat and browser passed. New O-E and H-E operational candidates implemented, all twelve full-scope items PARTIAL; no formal acceptance, paid calls or production release.


## 2026-12-03 — PR #16 continuation: transaction, typed plans and paired evaluation

| ID | Additional evidence this round | Remaining full scope |
|---|---|---|
| S-A | Current invariant ownership map in CARE_WORKFLOW_GUIDE.md; existing review oracle unchanged | Complete executable stable IDs and transaction/dirty scope coverage |
| S-B | SQL last-write rollback and parallel admin confirmation passed | Remaining per-operation preflight/tamper/fault combinations |
| S-C | Six seeded lifecycle scenarios added, initial five passed, final fixture lunch corrected pending CI | Independent generated negative sequences, shrinking and cross-service rule coverage |
| G-A | Typed causal/support edges 2 TP/0 FP/0 FN; OR and AND verified | Larger independently annotated multi-domain set and unknown-rate evaluation |
| H-A | 2–6 step verified read chain, final explicit manager draft with CAS | General typed DAG, cross-domain execution/independent failure evaluation |
| H-C | Opaque schedule receipts, no-op distinction, typed-plan transaction classification | Full rule/transaction/latency correlation and independent coverage |
| H-D | Existing task reasons plus outcome/date reason metadata, pending current CI | Full slot trust tiers and independent family metrics |
| O-A | Nine real solver phase results, existing priority behavior unchanged | Policy approval, broad timeout/infeasible and objective comparisons |
| O-B | Actual 4/8/12-task paired local/global, 1 affected, future rows preserved | Larger and diverse multi-event disruption/fallback workloads |
| O-D | Nine OPTIMAL synthetic duration cases with actual CP-SAT and replay | Trusted duration source, broader scenarios and independent evaluation |
| O-E | Schedule receipt links and local paired development workloads | Wider event language/constraints, independent evaluation |
| H-E | 12 hand-authored expected outcome/source cases passed, zero model calls | Independent relevance/citation/abstention benchmark and approved wider sources |

All PARTIAL. Source candidate bc2d7751475f62edb3ba8829ab758320945b184f; latest runs queued at capture (care 47034396463, chat 47034396488, document 47034396462, Graphify 47034396519). Do not equate earlier passing tests with current-head acceptance. All twelve full-scope requirements remain PARTIAL; production release remains unauthorized.

## PR #16 independent development checks, 2026-12-03

T01 locator scoring and neighbor selection, T05/T10 occupied-quarter checks and affected-shift lookup, T06 typed read fan-out, T07/T08 schedule clarification receipts, T11 estimation-policy input validation, T12 relative date handling and T13 role denial have development evidence. The T02–T13 partial candidates still require independent full-scope evaluation. T14 remains blocked by prerequisite gates.

T02–T04 / T07 follow-up: an applied administrative correction replay previously advanced session_version and invalidated a different pending preview. Two replays now keep the second preview usable and produce one persisted correction per confirmed action. This regression supplements the preview, transaction and trace requirements.


## PR #17 supplement — operational feature scope (2026-12-03)

Source attachments: Shelter_Local_Rescheduling_GUI_Spec_P17.md SHA256 0a75abac0f7d033b53b3c0a32de2346786e244dcd5998d90f5196ea0830c192c; P17_Chatbot_Resource_Impact_Addendum.md SHA256 cdee756096e4f5bce8ae8fe52374176f86d2862a0c854572f1550873b27d49f9. P17-A and GUI-01..15 preserved; P17-B/C/D new. This is a scoped operational development matrix, not a replacement or weakening of the frozen research requirements.

| IDs | Current candidate and evidence | State |
|---|---|---|
| GUI-01–15 | Original real local/global preview, policy, apply, revision, duplicate and no-chat coverage; pre-addendum 0a2715ff2d7208be88e34b46cec737352b783500 browser 37/37; new integration CI required | PARTIAL |
| B-01 | Plain text wrapping and safe React rendering; full long-message layout checks pending | PARTIAL |
| B-02 | Typed schedule dates/strategy/scope/quality/status, localized fallback; existing real local/global CP-SAT coverage and modified browser handoff test | PARTIAL |
| B-03–04 | Confirmed local feedback vs unknown, handoff and cancellation; exact new browser pending | PARTIAL |
| C-01 | Real HTTP future and current skill loss, exact scoped projection, preserved assignment | Development test PASS at 8d5886d1e8c598a4dc9c4f4659648f3f44b7ad73; full GUI pending |
| C-02 | Real HTTP proposed new staff, no write before confirm, candidate/duplicate create and no assignment | Development test PASS; full UI pending |
| C-03–05 | Daily override/quarter capacity, leave/zero, completed occupancy, deduplicated related task reasons; real shift fixture 5→0 capacity, 3 occupied | Development test PASS for fixture; additional capacity/time combinations pending |
| C-06–08 | Read-only snapshots, stale CAS, legacy rejection preserved, one event, no solver/placement write, denied invalid start and manual placement; addendum browser skill cancel/save case pending | PARTIAL |
| D-01–02 | Query-only current projection; reload/manual/save refresh and repair test, scoped/full comparison verified in one HTTP fixture; GUI pending | PARTIAL |
| D-03 | Individual skill/capacity/free-window/deadline candidate projection, no joint feasibility claim; additional fragmented-time and unknown cases pending | PARTIAL |
| X-01–02 | RBAC, CAS, duplicate create and real existing regression passed care 47141938109 and amendment 47141938159; all exact workflows required | PARTIAL |
| X-03 | Existing 7-width N3 captures; current responsive job pending and explicit new-state/manual assistive tests unverified | PARTIAL |
| X-04 | Exact cfa4fff: two staff, three dates, three states full/scoped/daily and urgent candidate equivalence; 117 weekly tests passed; 0 solver calls; full 0.49–0.54 ms, per-staff 0.33–0.40 ms; larger independent paired workload still pending | PARTIAL |

Source 8d5886d1e8c598a4dc9c4f4659648f3f44b7ad73; no full PR17 or research acceptance. No automatic dispatch, paid model or release authorization. See [N3 UX](N3_UX.md), [care authority](../CARE_WORKFLOW_GUIDE.md), [evidence](../TEST_EVIDENCE.md), [blockers](../BLOCKERS.md).


### P17 addendum CI observation — 2026-12-03
Tested source: `8d5886d1e8c598a4dc9c4f4659648f3f44b7ad73` (not the subsequent repair).
- 12 workflows finished: 9 passed, 3 failed (browser, document consistency, Graphify).
- Care: [run 47141938109](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47141938109), job 144379518981; 113/113 weekly tests passed, 52.285s; new-staff, skill scope and shift capacity impact markers passed, including no solver calls for preview, unchanged assignments, stale/duplicate rejection and preservation of completed work.
- Browser: [run 47141938313](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47141938313), job 144379738550; 37/38, 273.763s. Chat handoff passed. Resource-impact case failed at the final broad employee-name absence locator (11 matches remained). The reminder also renders legitimate candidate and capacity rows. This failure alone does not prove the target conflict remained or was cleared. Repair uses an exact affected-task ID row, checks its presence and reason before restoration and disappearance after restoration, and adds API verification of the same task ID; existing assignment, restored skill and zero solver/chat/apply assertions remain. New-head rerun required; no pass claimed.
- Responsive: [run 47141938122](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47141938122), job 144379519967; 98 pairs, zero overflow/small-target/axe violations/page errors; 585 axe incomplete checks, all located. Drag job 144379519621 passed. Physical device, screen-reader use and all new interactive states at every width are not independently verified.
- [Graphify run 47141938199](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47141938199): graph rebuilt, 178 files/3175 nodes/7535 edges, 32/32 and 7/10 retrieval checks, no regressions, artifact 15742929617. Workflow failed on semantic/care/n3/amendment review receipts; publish skipped. [Document run 47141938968](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47141938968) failed on the same receipts. No receipt fabrication, gate bypass, merge, deploy, or production changes. Branch remains outside the existing improve/** publisher scope. New-head evidence pending.


P17 continuation: exact 76ce4871 browser 38/38, including B handoff and C/D exact task identity after repair, N3 98 pairs passed; D-03, C-03/C-06, D-02 and X-01/X-04 receive additional fragmented/unknown-time, override, legacy rejection, manual repair and concurrent CAS tests. These additions remain pending exact-head CI, not final scope acceptance.

### P17 exact 9e143cb evidence update (2026-12-04 Asia/Taipei)

See TEST_EVIDENCE.md for exact run/job IDs and full limits. All 10 operational/research-regression workflow checks passed, two governance checks failed. Scope remains partial until the original specifications and ordinary/final gates are satisfied.

| ID | Newly verified evidence / remaining scope |
|---|---|
| GUI-01–04, GUI-07–09, GUI-11–12, GUI-15 | Real global/local GUI queries, policy selection, stale/duplicate guard, cancel/apply and actual Chatbot status; 39 browser tests; no model attempts in new chat status case. |
| GUI-05–06, GUI-10, GUI-13 | Existing backend true-local/quality/fallback, enum/permission and placement regressions; not all failure branches independently exercised via GUI. |
| GUI-14, B-01, X-03 | Four open regions x seven widths passed focus/overflow checks; 98 initial paired captures passed; physical/spoken assistive and per-state manual accessibility still unverified. |
| B-02–04 | Typed plan, real handoff, actual cancel/stale/apply verified; unknown network-result and every no-change/failure/quality branch still not independently tested. |
| C-01–02 | Six resource HTTP tests include new staff and skill loss, unchanged placement, exact reminder identity and restoration in browser; new staff GUI case not separately verified. |
| C-03–05 | Leave/zero, default versus override, completed occupancy, fragmented/unknown interval, multiple reasons and capacity deficit tests; remaining combinations not independently exhaustive. |
| C-06–08, D-01–03 | Read-only snapshots, rejected/stale/duplicate/concurrent confirmation, manual repair with unrelated conflict retained, no solver, real cancel/save/reload/restore; no blanket joint feasibility claim. |
| X-01–02 | 116 weekly, 39 browser, existing amendment, care, hybrid, semantic, chat, research and other functional regressions passed at tested source. |
| X-04 | Scoped/full equality on exercised fixtures, solver_calls=0; wider composite workload, independent paired performance measurements and equivalence not established. |

No formal review receipt, protected research change, or release approval in this update.

### P17-DG v1.0 (part of P17)

| DG test | Reproducible evidence | Scope of verification |
|---|---|---|
| T01–02 | test_t01, test_t02 in tests/test_document_governance.py | Decoration vs safety visibility and new consumers; legacy review still enforced |
| T03–04 | test_t03_t04, original RBAC/schedule/transaction HTTP suites | Transitive eligibility, role and DB contract impact |
| T05–07 | test_t05, test_t06_t07, test_bounded_graph_impact | Progress-only, shared, dynamic, additions/removals, renames, cycles |
| T08–13 | test_t08, test_t09_t10_t11_t13_t21_t22, test_t12_t24 | Scope, impersonation, revocation, migration, stale head/base and protected authority; positive identity mocked |
| T14–18 | test_t14_t15, test_t16, test_t17, test_t18, test_graphify_retrieval.py | Freshness, determinism, history, references, generated bytes; real rebuild required |
| T19–20 | test_t19, CI audit/bytewise repeat, local document_sync --base/--revision | Exact candidate, missing/skipped/failed workflows, shared CLI; check actual candidate separately |
| T21–22 | test_t09_t10_t11_t13_t21_t22, document_review.py | Mock scoped reviewer passes; real independent owner/protection/approval BLOCKED |
| T23 | Original A–D matrix above; isolated browser, N3, weekly, security and existing workflows | Latest complete set and manual/independent items required |
| T24 | test_t12_t24 plus Git receipt blob comparison with initial ca3193e9 | Shadow rollback/dry-run; formal migration not activated |
| T25 | test_t25 plus candidate vs baseline timed CLI and offline build | 750-node cyclic graph; record measured costs in delivery evidence |

The trusted owner must accept classification, dependencies and any transition. The initial four failed content reviews are not classified as unrelated. External reviewer/independent evaluation, research and release gates remain outstanding.


P17 exact cfa4fff evidence: 12/12 workflows terminal, 10 success and 2 failures (ordinary document and Graphify review). Weekly 117/117 (53.260s), browser 41/41 (270.926s), four reflow regions x seven widths, N3 98 paired captures with zero candidate observed overflow, small-target diagnostic, axe violating nodes and page errors; 585 incomplete observations still not manually resolved. Governance lifecycle 51/51 (0.522s). DG-T06/T08/T13/T20 and T22 review preparation extended with an unsigned, exact-head review packet and negative tests; actual new CI pending. No DG-T22 positive real approval or DG-T24 live migration, no independent research/operational release claim.


DG-T09/T11/T13/T21/T22/T24 continuation: exact e7fcfff unsigned owner-review packet generated (54/54 lifecycle tests), no approval. Add guarded external rollback-anchor and signer disable fixtures, actual new CI pending. External independent storage/authority, recovery/rotation, live cutover, and strict research acceptance remain BLOCKED; do not mark parent DG acceptance VERIFIED.


DG-T20/T25 candidate: exact c59c290 59/59 lifecycle tests, guarded anchor/revocation development fixtures verified. Add packet recomputation from exact Git objects and supplied fresh index with entire packet comparison; existing Graphify workflow integration and nine paired development workload measurements pending exact new CI. No positive real Owner approval, independently annotated workload, actual live migration or release claim. All existing parent acceptance states preserved.


Exact 2e222fb DG-T20/T25: 61/61 lifecycle tests; paired nine synthetic development fixtures, legacy unsafe reuse 6→shadow 0 and unrelated review 1→0, unknown groups/reasons 6, large 128-path/258-contract case wall 17.217→37.726 ms, traced peak 209353→444028 B. No independent workload/historical false-positive proof. Exact c59c290 GUI-14/X-03 failed at width 768 during resource reminder viewport change; candidate bounded sidebar width and multi-frame tests pending. Preserve PARTIAL, not full accessibility or operational acceptance.

Exact 2e8bddd browser 41/41 with 768px transition repair, weekly 117/117 and lifecycle 61/61; 10/12 workflows success, ordinary review/publication still blocked. DG-T09/T11/T13/T21/T22/T24 candidate adds two SQLite namespace negative fixtures (TEMP checkpoint masking revocation; TEMP ledger/attached/volatile stores), exact CI pending. No real independent identity, migration, review or production acceptance claim.

Exact d8230a0 lifecycle 63/63, both guarded SQLite namespace tests passed. DG-T09/T11/T13/T21/T22/T24 candidate planned dual-signature rotation with epoch invalidation, retired-key/nonce denial, exact anchored CAS and second-commit outage negative fixtures. Actual new CI pending; compromised/lost-key recovery and external trust/cutover remain BLOCKED. No acceptance state promoted.

Exact 8c7fd25 66/66 lifecycle including three planned rotation fixtures; ordinary review remains failed. DG-T09/T11/T13/T21/T22/T24 read-only recovery inspection candidate for exact externally pinned checkpoint, matching backup, divergent/revoked/aliased/unavailable snapshots and exclusive output. Actual recovery and lost/compromised key handling remain BLOCKED; no acceptance promotion.

Exact bae925b lifecycle 69/69, browser 41/41, weekly 117/117, 10/12 workflows; DG-T13/T21/T22 candidate classic main branch protection exact context/App ID and bypass diagnostics with two negative fixture methods. External identity, rulesets, actual enforcement, signed migration, seven reviews and independent acceptance remain blocked. New exact CI pending.

Exact 05d8f4f: 71/71 lifecycle, 41/41 browser, 117/117 weekly, 10/12 workflows. GUI-06/10 candidate distinct real missing-baseline fallback UI, cancellation preservation and authenticated/unauthenticated rejection tests pending exact CI. GUI-05 exact local UI remains partial; B-03 unknown cancellation and C-02 new employee GUI already exercised in prior and current browser suite. No formal acceptance promotion.


2026-12-04 owner scope change: DG-01..08 independent operational governance rollout is canceled, not accepted or VERIFIED. Its historical test evidence stays intact. The current operational gate is automatic document integrity plus exact-source Graphify and existing functional CI; original P17 operational requirements and independent research criteria remain unchanged. See [DOCUMENT_SYNC.md](DOCUMENT_SYNC.md).
