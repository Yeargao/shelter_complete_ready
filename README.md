# Shelter AI — 收容所管理系統

現行專案入口。此文件只負責導覽；實際規格、程式、測試與研究證據由下列權威來源維護，不另建立重複的知識圖譜。

| 資訊 | 權威來源 |
|---|---|
| 開發及安全規範 | [AGENTS.md](AGENTS.md) |
| 當前分支、驗收及阻擋 | [CHECKPOINT.md](CHECKPOINT.md)、[BLOCKERS.md](BLOCKERS.md) |
| 需求與研究協定 | [MASTER_PLAN.md](MASTER_PLAN.md)、[需求矩陣](stages/REQUIREMENTS_MATRIX.md) |
| 照護與異常回報 | [CARE_WORKFLOW_GUIDE.md](CARE_WORKFLOW_GUIDE.md)、[異常回報](stages/REPORT_AMENDMENT_REVIEW.md) |
| Hybrid Agent | [N2 架構](stages/N2_SEMANTIC_ARCHITECTURE.md)、[backend/chat_semantic.py](backend/chat_semantic.py) |
| 程式依賴與檢索 | [GRAPHIFY.md](GRAPHIFY.md)、[Graphify INDEX](graphify-out/INDEX.md) |
| 文件治理 | [DOCUMENT_SYNC.md](stages/DOCUMENT_SYNC.md) |
| UI/UX、測試與歷史證據 | [N3 UX](stages/N3_UX.md)、[TEST_EVIDENCE.md](TEST_EVIDENCE.md) |
| 部署現行政策 | [DEPLOYMENT_GATE.md](stages/DEPLOYMENT_GATE.md) 的 Active policy |
| BIFOR / XGBoost 第三方授權 | [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)；隔離展示啟動方式見 [CARE_WORKFLOW_GUIDE.md](CARE_WORKFLOW_GUIDE.md) |

舊版 README_V2/V3、整合說明、歷史研究資料及歷史測試結果不代表目前狀態。現行工作以 CHECKPOINT.md 頂部唯一區塊及 BLOCKERS.md 頂部清單為準；依需求 ID、SHA 或標題查 TEST_EVIDENCE.md 原始證據，不把歷史結果當新版本驗收。請核對目前 SHA、Graphify 及 CI。正式規格與實際原始碼分別作為需求和行為依據。

## 現行執行與歷史研究的界線

正式服務使用 `backend/requirements.txt`，不安裝 LightGBM 或 CatBoost。舊機器學習預測及模型評估 API 維持最小 fail-closed 410 相容邊界（未知快取客戶端）；原 `/evaluation` 導向現行頁面。健康行政、照護、資源配置、現行使用說明與 Gemini 功能仍保留（後端隔離評估仍依既有測試契約）。退役專屬模型、訓練資料、訓練／推論程式及專屬回歸移出現行 Git tree；原始資料與歷史測試可透過固定 SHA 在隔離工作區重現，參見 [退役模型歷史索引](stages/RETIRED_MODEL_HISTORY.md)。候選尚待 CI 驗證，不代表研究驗收。

## 功能與資料權威位置

動物／入所期間、照護紀錄、衍生任務、異常回報、排程、對話與權限以實際原始碼及需求為準：

| 資訊 | 原始碼／規格入口 |
|---|---|
| 動物、帳號與 API 權限 | [main.py](backend/main.py)、[stay_scope.py](backend/stay_scope.py) |
| 業務狀態與合法照護結果 | [care_workflow.py](backend/care_workflow.py)、[照護規格](CARE_WORKFLOW_GUIDE.md) |
| 任務因果及衍生依賴 | [task_instance_graph.py](backend/task_instance_graph.py)、[dependency_policy.py](backend/dependency_policy.py) |
| 異常回報、交易與歷史 | [report_amendment.py](backend/report_amendment.py)、[recovery_routes.py](backend/recovery_routes.py)、[report_history.py](backend/report_history.py) |
| 資料庫 schema／增量遷移 | [weekly_schema.py](backend/weekly_schema.py)、[migrations](backend/migrations/) |
| 排程、技能、時間、請假與資源限制 | [weekly_schedule.py](backend/weekly_schedule.py)、[staff_leave.py](backend/staff_leave.py)、[local_schedule_policy.py](backend/local_schedule_policy.py)；驗收以原始排程 T01–T14 與實際證據為準 |
| Function Registry、會話及模型預算 | [chat_semantic.py](backend/chat_semantic.py)、[dialogue_state.py](backend/dialogue_state.py)、[llm_service.py](backend/llm_service.py) |
| 現行 API Schema | 本機啟動後 `/openapi.json`；[runtime contract tests](tests/generate_runtime_contract.py) |
| 現行 UI | [App.tsx](frontend/src/App.tsx)、[ResourcePage.tsx](frontend/src/pages/ResourcePage.tsx)、[StaffHome.tsx](frontend/src/pages/StaffHome.tsx) |

舊總覽規則式飼料／照護估算展示已移除（包括手機）。即時收容容量、工時、待辦及異常不變。舊資料庫估算欄位及相容性 API 回傳欄位未刪除；正式庫存與派工查詢仍按既有業務契約執行。

## 現行本機開發指令

在隔離測試資料環境，後端從 `backend/` 執行 `python -m uvicorn main:app --host 127.0.0.1 --port 8001`，依賴用 `python -m pip install -r backend/requirements.txt`（在根目錄）。前端從根目錄執行 `npm --prefix frontend ci`、`npm --prefix frontend run dev` 或 `npm --prefix frontend run build`。環境變數見 `.env.example`；不得連到 production 資料庫做測試。以最新 CI 實際證據判定可合併性。


## 2026-12-04 排程介面簡化（開發分支，尚未驗收）

依本次需求，員工重新排程僅顯示任務變動與排程操作；局部求解預設停用，保留演算法及隔離測試。全域排程仍須預覽後明確確認，舊局部草案不可套用。移除舊版更正申請及未解決資源衝突的前端入口與全站提醒，不刪除歷史業務資料。員工及請假編輯使用共用置中對話框。

## Historical notes — not current release status

### 2026-12-01 — PR #14 additional retired demo assets

Old offline rule-estimate and global demo-reset implementations, preview CSV, reset-only manifest and dedicated reset test have been removed from the current candidate. The five old reset endpoints are hidden from OpenAPI and retain only explicit fail-closed responses for cached clients. Historical replay is pinned in stages/RETIRED_MODEL_HISTORY.md; current data, migration and safety tests remain.


### 2026-12-03 — PR #16 natural-language schedule and shelter knowledge

Draft PR #16 only; not yet deployed. Managers can ask 「預覽重新排程 今天 局部」 or 「幫我從明天開始重新排程，緊急任務優先」, then review and explicitly save in 資源配置. Staff/manager can ask 「知識庫：健康照護」 or 「知識庫：傷病治療尚未康復的下一步」; role-restricted operations and unknown topics are handled without inventing answers. See [N2](stages/N2_SEMANTIC_ARCHITECTURE.md), [care guide](CARE_WORKFLOW_GUIDE.md), [matrix](stages/REQUIREMENTS_MATRIX.md) and [tests](TEST_EVIDENCE.md).

## 領養媒合（開發中，尚未驗收）

[合成退養風險研究](research/adoption/README.md) 為最新使用者授權方向：自生 41,920 配對事件及 80 展示犬、14+7 特徵、模擬退養標籤。合成評估不代表真實成功率或論文重現；目前既有 PetMatch 執行中路徑保留，待新模型、隔離資料庫與 API/UI 驗收後切換。原生產資料及照護流程不變。

後端依賴以 backend/requirements.txt 與 backend/constraints.txt 管理；CI 明列 FastAPI 安裝時使用同一 constraints，暫時固定最近實測可用的 OpenTelemetry API 版本，避免新依賴解析造成 HTTP 測試失敗。
