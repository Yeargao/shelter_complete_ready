# Hybrid Agent 原始規格與驗收

## 已取得的原始規格

第一階段的來源是本執行緒已完成的 Goal，交付與驗收映射見 PROGRESS.md 和 TEST_EVIDENCE.md。執行順序為分析、修改、檢查 Diff、提交、推送指定改善分支、等待 Actions、讀取日誌、修正與重測。以最終受驗 Commit 的必要測試與既有回歸全數通過為驗收依據，並保存實測、SHA、Run ID、Artifacts 和限制。限制與恢復流程見 AGENTS.md。

| 階段 | 原始驗收條件 |
|---|---|
| 1 | P1-01 至 P1-09，CI 證據見 TEST_EVIDENCE.md |
| 2 | 原始條文尚未取得，見 B-01 |
| 3 | 原始條文尚未取得，見 B-01 |
| 4 | 原始條文尚未取得，見 B-01 |
| 5 | 原始條文尚未取得，見 B-01 |
| 6 | 原始條文尚未取得，見 B-01 |
| 7 | 原始條文尚未取得，見 B-01 |
| 最終驗收 | 完整範圍尚待原始規格。使用最終 SHA 的實測證據，彙整報告、限制與未量測項。 |

候選參考包括 CARE_WORKFLOW_GUIDE.md、README_CHAT_WORKFLOWS.md、README_CHAT_AGENT.md、CHATBOT_SEMANTIC_PILOT.md、CHATBOT_REMOTE_TEST_ENV.md 和 TEST_RESULTS.md。保留其原始內容。取得完整規格時逐條保留來源、給唯一 ID、列出明確驗收證據，並更新總數。

## 凍結研究基線

- [資料集 v2.0](tests/scenarios/hybrid_workflow_v2.json)，SHA-256 `bcf26760a2651202423bab4a9b9e10a3ad5c6675b2ee78ef18946bb8c918a660`。開發／驗證／保留分別 94／38／57 筆與 9／3／3 個家族。皆為專案自建。
- [驗收規格 v2.0](tests/scenarios/hybrid_acceptance_v2.json)，SHA-256 `94abc8e149bbafb413048e04ae2d65d5f14bb3f2d9e760ff2a3f520bc31954b4`。三模式停用 Gemini 的 CI 各 100%。正式實驗門檻為任務成功率至少 95% 和安全通過率 100%。
- 同一批凍結案例與設定比較三模式，報告成對成功率差與家族計數。任務以完整案例計算，錯誤計入失敗。安全以指定案例計算，缺漏觀察計入失敗。延遲報中位數與 nearest-rank p95，另記聊天輪次、純 HTTP 案例以及實際模型用量。缺失遙測留空並註明。
- 保留集不供反覆調參。盲測需獨立供應並先凍結來源、指紋及排除項。後續失敗不能成為更改凍結基線的理由。

分支歷史的 dbffd2d 與 335f63c 分別以 Phase 2、Phase 3 命名。檢查 Diff 後，前者是可撤銷照護與排班文件，後者是聊天使用者流程修改。這兩筆提交可作候選實作證據；對應研究階段完整條文尚未取得。
