# 開發與中斷恢復規則

只在 `improve/chatbot-shared-migration` 修改、提交、推送。維持 Draft PR #4。禁止修改或推送 main、合併、取消 Draft、Force Push、操作或查詢 Vercel、使用正式資料庫或改動無關功能。保留既有研究文件、回歸測試和門檻。正式驗收使用 GitHub Actions，核對實際 checkout SHA、日誌和 Artifacts。

## 恢復順序

每次新 Session、上下文壓縮、Goal 恢復或對話重啟，先讀 AGENTS.md、MASTER_PLAN.md、PROGRESS.md、CHECKPOINT.md、BLOCKERS.md。查核實際位置後讀取 stages/ 中當前階段、必要前置階段、DECISIONS.md 和 TEST_EVIDENCE.md。最終驗收時重查八份規格、需求矩陣與可取得原始來源。先執行下列狀態核對：

```powershell
git status -sb
git branch --show-current
git rev-parse HEAD
git ls-remote origin refs/heads/improve/chatbot-shared-migration
gh run list --branch improve/chatbot-shared-migration --limit 20 --json databaseId,headSha,status,conclusion,workflowName
```

以執行結果校正文件。進行中的 Run 按原 ID 監控。失敗時用 `gh run view <id> --log-failed` 查原因。檢查並保留工作區與暫存區原有修改，接續原子任務。已驗收功能不得重做。規格缺失時保留原來範圍並查找原始來源，不能自行定義階段或驗收範圍。

## 保存節點

每次開始子任務、完成重要修改、提交、推送、取得 Run ID、Actions 成功或失敗、改變方案、發現問題或外部阻礙、完成驗收或開始下一階段，立即更新 CHECKPOINT.md 與 PROGRESS.md。根據事件更新 DECISIONS.md、BLOCKERS.md 或 TEST_EVIDENCE.md。預期壓縮或中斷前也保存；每個節點都保存，讓突然停止時仍可從最近紀錄恢復。持續完成不受阻礙的工作。

在合理節點把文件與相關實作一起提交並正常推送。提交後和推送後立即更新本機 checkpoint；在下一個提交帶上這些事件，避免為了記錄提交自己的 SHA 產生無限提交。只有純進度文件提交可以使用 GitHub 的 `[skip ci]`，任何程式、資料集、Workflow 或測試變更均走原測試流程。文件跳過 CI 的提交不能宣稱該提交通過完整測試。

## 研究保護

遵守 MASTER_PLAN.md 的凍結規格。開發及調參使用開發資料，驗證依規格使用驗證切分，保留集僅供預定的評估。缺少外部盲測或金鑰時如實記錄。任何會使用 Gemini 的 run 或重跑，先依 TEST_EVIDENCE.md 的共用台帳保留上限，再觸發。每次重試也消耗保留額度。台帳不完整或未取得授權額度時保持 Gemini 停用。任何文件、程式、Commit 或 Log 都不得包含金鑰。

## 連續自主開發

繼承已驗收的第一階段，接續目前 Goal 的第二至第七階段與最終驗收。自主分析問題、選擇最貼合原始規格且安全、最小範圍的實作，記錄決策。一般技術選擇、程式修改及階段切換直接執行。測試失敗時讀取日誌、修正及重測，持續完成其他可執行工作。

依既有授權完成 Commit、指定分支正常 Push、Actions 與日誌查核。外部資源或權限受阻時立即填入 BLOCKERS.md 並接續獨立工作，同步保存 CHECKPOINT.md 和 PROGRESS.md。遵守系統要求的安全授權及現有分支、Draft、正式資料與部署限制。Gemini 所有 Workflow 累計上限維持 3,000 次與估算 USD 5，失敗最多額外重試 2 次，每次均計入。保留目前 Goal。

## Graphify 索引

讀取 [GRAPHIFY.md](GRAPHIFY.md) 及索引 metadata；優先查詢當前任務的局部索引，再驗證原始碼。圖譜僅作定位，不取代研究規格及測試證據。無索引或過期時直接讀必要原始碼，不能阻擋工作。

## 新計畫分支範圍（2026-11-29）
本段適用於 `improve/shelter-hybrid-ux-20261129` 的「Shelter 系統架構與使用體驗全面改善計畫」。PR #4/#5 已合併，舊分支與 Draft 限制屬歷史計畫，不適用此新分支。以 main 945d5a3 為基線，先重建並核對 Graphify，再完成後端 Hybrid Agent 與零視覺差異驗收，最後才能進行前端 UI/UX；各階段獨立提交、集中 CI、保存證據。全部通過後方可正常整合 main 並檢查 Vercel 部署。正式資料庫、Force Push、預算重置、降低既有安全及視覺門檻仍禁止；歷史 Gemini 未對帳時禁用付費研究。不可將舊 SHA 的 CI 視為新驗收。
