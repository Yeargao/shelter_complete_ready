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

舊版 README_V2/V3、整合說明、歷史研究資料及歷史測試結果不代表目前狀態。請先核對目前 SHA、Graphify 及 CI。正式執行以原始碼及正式需求為準；本 PR 尚未完成合併前驗收。

## 現行執行與歷史研究的界線

正式服務使用 `backend/requirements.txt`，不安裝 LightGBM 或 CatBoost。舊機器學習預測及模型評估 API 已退役（410），原 `/evaluation` 導向管理者的 `/ai-tools` 或員工工作台。實際健康行政、照護、資源配置、現行 AI 評估與 Gemini 功能仍保留。歷史模型程式 `backend/stage2_service.py`、`backend/occupancy_dashboard.py` 及 `stage2_training/`、`models/` 僅供離線重現，不掛載至正式 HTTP。`stage2_training/requirements.txt` 是歷史訓練環境，不是正式服務的安裝清單。舊版說明及 CI 歷史基線保留原貌；現行候選尚待驗收。

如需在獨立環境重現已保存的模型（只使用可信專案模型及測試資料，不連線正式資料庫）：

```bash
python -m venv .venv-legacy-models
# Linux/macOS; Windows 使用 .venv-legacy-models/Scripts/python.exe
.venv-legacy-models/bin/python -m pip install -r backend/requirements.txt 'catboost>=1.2.8,<2' 'lightgbm>=4.0,<5'
.venv-legacy-models/bin/python -m unittest discover -s tests -p test_stage2_integration.py -v
.venv-legacy-models/bin/python -m unittest discover -s tests -p test_resource_coverage.py -v
```

## 功能與資料權威位置

動物／入所期間、照護紀錄、衍生任務、異常回報、排程、對話與權限以實際原始碼及需求為準：

| 資訊 | 原始碼／規格入口 |
|---|---|
| 動物、帳號與 API 權限 | [main.py](backend/main.py)、[stay_scope.py](backend/stay_scope.py) |
| 業務狀態與合法照護結果 | [care_workflow.py](backend/care_workflow.py)、[照護規格](CARE_WORKFLOW_GUIDE.md) |
| 任務因果及衍生依賴 | [task_instance_graph.py](backend/task_instance_graph.py)、[dependency_policy.py](backend/dependency_policy.py) |
| 異常回報、交易與歷史 | [report_amendment.py](backend/report_amendment.py)、[recovery_routes.py](backend/recovery_routes.py)、[report_history.py](backend/report_history.py) |
| 資料庫 schema／增量遷移 | [weekly_schema.py](backend/weekly_schema.py)、[migrations](backend/migrations/) |
| 排程、技能、時間與資源限制 | [weekly_schedule.py](backend/weekly_schedule.py) |
| Function Registry、會話及模型預算 | [chat_semantic.py](backend/chat_semantic.py)、[dialogue_state.py](backend/dialogue_state.py)、[llm_service.py](backend/llm_service.py) |
| 現行 API Schema | 本機啟動後 `/openapi.json`；[runtime contract tests](tests/generate_runtime_contract.py) |
| 現行 UI | [App.tsx](frontend/src/App.tsx)、[ResourcePage.tsx](frontend/src/pages/ResourcePage.tsx)、[StaffHome.tsx](frontend/src/pages/StaffHome.tsx) |

舊總覽規則式飼料／照護估算展示已移除（包括手機）。即時收容容量、工時、待辦及異常不變。舊資料庫估算欄位及相容性 API 回傳欄位未刪除；正式庫存與派工查詢仍按既有業務契約執行。

## 現行本機開發指令

在隔離測試資料環境，後端從 `backend/` 執行 `python -m uvicorn main:app --host 127.0.0.1 --port 8001`，依賴用 `python -m pip install -r backend/requirements.txt`（在根目錄）。前端從根目錄執行 `npm --prefix frontend ci`、`npm --prefix frontend run dev` 或 `npm --prefix frontend run build`。環境變數見 `.env.example`；不得連到 production 資料庫做測試。以最新 CI 實際證據判定可合併性。
