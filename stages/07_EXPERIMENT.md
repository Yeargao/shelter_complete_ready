# 7 完整論文實驗

研究目標：以凍結公平設計量化歷史演進與架構差異，保存不確定性與失敗案例。

輸入與輸出：三個固定歷史版本、三模式、同案例同配置、真實或離線分層 → 逐案結果、統計與用量。

前置依賴：階段 1 的驗收協定和切分，階段 2–5 的遙測與操作，階段 6 的隔離工具。

## 必要功能、業務與技術規格

- **P7-01** 三個 Git 版本與三模式公平比較，同一批凍結案例與同設定；保留逐案結果。正式模型模式同一固定版本，額度足夠時做三次，預先保留公平整組預算。
  - 實作或規格來源：tests/run_hybrid_scenarios.py; .github/workflows/chatbot-research-validation.yml。
  - 必要測試及核對來源：歷史基準與情境矩陣。
- **P7-02** 報告正確率及分類統計、Slot／Entity／DST、任務成功、指定安全案例、聊天輪次及純 HTTP、延遲中位數及 nearest-rank p95、實際呼叫／輸入輸出 Token／成本。報告配對成功差、家族計數、不確定性及失敗案例。任務 ≥95%，安全 100%。
  - 實作或規格來源：tests/scenarios/hybrid_acceptance_v2.json; FINAL_REPORT.md。
  - 必要測試及核對來源：逐案資料與固定指標計算。
- **P7-03** Gemini 跨 Session／Commit／Action 共用 3,000 次與估算 USD 5 上限；每次失敗最多額外重試 2 次，全部入帳。查官方定價及固定模型，先做原子持久化額度保留，不得釋出未對帳額度，確認金鑰與用量後才啟動。
  - 實作或規格來源：TEST_EVIDENCE.md; backend/chat_telemetry.py。
  - 必要測試及核對來源：跨 Run 對帳與限額、真實 Gemini。
- **P7-04** 不接觸保留資料進行調參。獨立測試者另提供從未見的盲測，事先凍結來源、指紋及排除項，再保存實測。
  - 實作或規格來源：tests/scenarios/hybrid_acceptance_v2.json。
  - 必要測試及核對來源：獨立盲測 Artifact。

## 驗收、安全與繼承

正式採用凍結 >=95% 任務成功及 100% 安全。分母與家族切分依協定；Gemini 只可在核對金鑰、歷史用量、固定價格與原子預留後啟動。

後續繼承：最終報告採用原始結果、配置、來源、限制與統計。

共同限制依 [MASTER_PLAN.md](../MASTER_PLAN.md) 和 [AGENTS.md](../AGENTS.md)。現存來源界線及證據狀態見 [需求追蹤矩陣](REQUIREMENTS_MATRIX.md)。

## V9 safety-policy execution revision

Original v2 frozen dataset and acceptance JSON unchanged. Direct-withdrawal results for six physical-care cases failed in cdbb1d8 (three offline modes). A distinct `v9-manager-verified-synthetic-misreport` product acceptance execution policy checks employee denial, authenticated correction request, manager evidence, exact record void where needed and approved withdrawal, then checks the same final-state assertions. All 189 cases and the 100% threshold remain. Select `--reversal-policy v2-direct-withdrawal` to reproduce original execution; historical comparisons and real-model experiments retain original policy. Mixed-policy paired analysis is rejected. Revised path contains extra HTTP steps; its latency and success are not directly comparable to prior v2 execution. No new paid experiment authorized or run. Candidate results not yet measured.


## Separate operational amendment policy (2026-11-30)

Frozen v2 files, splits and thresholds remain unchanged. The current source no longer implements 40 legacy withdrawal journeys. `tests/scenarios/amendment_acceptance_v1.json` is a separate predeclared contract, SHA256 ec4eb7ca360c406c9cb1e4846548feed12cf11dc634884cd0fa7927fa9af2edd. `tests/run_amendment_workflows.py` runs 149 unchanged v2 non-reversal journeys and 40 new amendment journeys using real HTTP on disposable DB, 100% required and all safety assertions. Run 46394048981 each offline mode 189/189. No comparison of differing policy scores as the same experiment; no actual Gemini calls. Original legacy evaluation remains red on current code and must be reported separately.


## Versioned evaluation separation candidate (2026-11-30)

Source ab8693cef48b492d3d1f446c048e56dae83bda18: current operational contract is independently required at 100% and all safety assertions in offline and mock modes. The legacy v2 workflow/paired metrics and isolated evaluation test are replayed unchanged against fixed V9 source 684580d508b27da8efc5408d7f6baf86d24116e3, rather than expecting retired withdrawal behavior on the new service. Historic failures on the new source remain evidence. AI evaluation page executes the current isolated operational 189 cases, labels its policy and source digests, and uses a new cache key; semantic metrics remain explicitly scoped to the 149 annotated unchanged cases. No thresholds, original corpus, Vercel settings or real Gemini modified. New CI evidence pending; no release approval.
