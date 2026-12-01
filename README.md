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
