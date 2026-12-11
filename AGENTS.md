# 開發與中斷恢復規則

Latest owner authorization 2026-12-11 10:25 Asia/Taipei: temporary demonstration functionality, one normal main fast-forward permitted without new formal acceptance; this does not waive security, privacy, USD 0, no force-push, no production data mutation, or the separate N2/N3/NF research gates. Existing native auto-deploy only; do not claim tests that were not run or trigger duplicate deployments. Preserve prior evidence. Gemini requested last; use existing authorized key and independently verified free tier, not a new paid service.

Latest owner authorization 2026-12-07 16:04 Asia/Taipei: V8 actual integrated application acceptance, necessary public standard-runner GitHub CI, then one normal main merge and native deployment verification only after the required gates and free allowance are verified. This is V8-specific operational authorization, not formal N2/N3/NF research acceptance. Keep USD 0, LLM_ENABLED=0 in production, no real LLM transport, no budget/plan/env changes, no production data mutations, no force-push or duplicate manual deployment.

Latest owner authorization 2026-12-07 10:18 Asia/Taipei: continue V7 acceptance, then push to main only after verified necessary acceptance. This supersedes the old V6-specific branch scope for V7 only. Keep USD 0 hard limit, public standard free runners, no provider LLM transport, no budget/plan/environment changes, no production DB mutation, no force-push or manual repeat deployment. Strict N2/N3/NF research criteria and frozen data remain unchanged.

目前開發分支及 PR 以 CHECKPOINT.md 頂部 Active Checkpoint 為唯一現行狀態；舊分支及 PR 僅作歷史證據。以最新 CHECKPOINT.md 為準。使用者於 2026-11-29 明確要求直接開始 N3，允許獨立 N3 開發先行；N2 仍未驗收，全部必要驗收通過後方可正常整合 main 並核對 Vercel。禁止 Force Push、使用正式資料庫、改動無關功能及降低既有門檻。正式驗收使用 GitHub Actions，核對實際 checkout SHA、日誌與 Artifacts。

## 恢復順序

每次新 Session、上下文壓縮、Goal 恢復或對話重啟，先讀本文件、CHECKPOINT.md 第一個 `---` 前的唯一現行區塊及 BLOCKERS.md 第一個 `---` 前的現行問題。確認當前任務後再讀 MASTER_PLAN.md、適用的原始規格與 stages/ 需求矩陣／領域權威；正式驗收仍須重查完整凍結規格。PROGRESS.md、歷史 checkpoint、DECISIONS.md、TEST_EVIDENCE.md 原始證據依需求 ID、SHA 或證據標題定位，非預設全文讀取，TEST_EVIDENCE 仍維持 append-only。先執行下列狀態核對：

```powershell
git status -sb
git branch --show-current
git rev-parse HEAD
git ls-remote origin "refs/heads/$(git branch --show-current)"
gh run list --branch (git branch --show-current) --limit 20 --json databaseId,headSha,status,conclusion,workflowName
```

以執行結果校正文件。進行中的 Run 按原 ID 監控。失敗時用 `gh run view <id> --log-failed` 查原因。檢查並保留工作區與暫存區原有修改，接續原子任務。已驗收功能不得重做。規格缺失時保留原來範圍並查找原始來源，不能自行定義階段或驗收範圍。

## 保存節點

每次開始子任務、完成重要修改、提交、推送、取得 Run ID、Actions 成功或失敗、改變方案、發現問題或外部阻礙、完成驗收或開始下一階段，更新 CHECKPOINT.md 的唯一現行區塊；PROGRESS.md 僅保留必要歷史事件或指向證據，不再複製現行摘要。根據事件更新 DECISIONS.md、BLOCKERS.md 或 TEST_EVIDENCE.md。預期壓縮或中斷前也保存；每個節點都保存，讓突然停止時仍可從最近紀錄恢復。持續完成不受阻礙的工作。

在合理節點保存相關實作與文件；只有最新使用者明確授權時才能提交或推送對應範圍。提交後和推送後立即更新本機 checkpoint；在下一個提交帶上這些事件，避免為了記錄提交自己的 SHA 產生無限提交。不得任意 Skip CI；程式、資料集、Workflow、測試及文件均遵守現行 CI 政策。歷史純進度提交的跳過紀錄不等於完整驗收。

## 研究保護

遵守 MASTER_PLAN.md 的凍結規格。開發及調參使用開發資料，驗證依規格使用驗證切分，保留集僅供預定的評估。缺少外部盲測或金鑰時如實記錄。任何會使用 Gemini 的 run 或重跑，先依 TEST_EVIDENCE.md 的共用台帳保留上限，再觸發。每次重試也消耗保留額度。台帳不完整或未取得授權額度時保持 Gemini 停用。任何文件、程式、Commit 或 Log 都不得包含金鑰。

## 連續自主開發

繼承已驗收的 N1，接續目前 Goal 的 N2、N3 與最終驗收。自主分析問題、選擇最貼合原始規格且安全、最小範圍的實作，記錄決策。一般技術選擇、程式修改及階段切換直接執行。測試失敗時讀取日誌、修正及重測，持續完成其他可執行工作。

以最新使用者明確授權為準；本次使用者於 2026-12-06 23:27（Asia/Taipei）明確授權 PR28 手機助理遮擋、無障礙判讀及相關 UI/UX 改善，必要免費 GitHub Actions 通過後正常更新 main 並查核 Render、Vercel 正式部署。維持 USD 0，額度不足即停止；僅允許對此受驗版本的一次非強制 main 更新，不手動重複部署，不變更正式資料、方案、環境或其他 PR。研究完整驗收獨立保留。外部資源或權限受阻時立即填入 BLOCKERS.md 並接續獨立工作，同步更新 CHECKPOINT.md 的現行區塊，歷史事件依需求定位於 PROGRESS.md。遵守系統要求的安全授權及現有分支、Draft、正式資料與部署限制。Gemini 全專案累計上限維持 3,000 次（非免費額度或呼叫授權），新增實際付費上限 USD 0；舊估算 USD 5 僅屬歷史規格及 Mock 測試，不是支出授權。真實 transport 保持停用，未取得可獨立驗證的免費使用與帳單證據不得呼叫、重試或替換模型／金鑰／專案；亦不得啟用付費服務。GitHub Actions 維持帳戶 USD 0 硬性預算及超額阻擋；只允許標準免費 runner，不新增付費方案、預算、runner、無界重跑或重複 Artifact。保留研究及驗收證據，不為降低成本擅自刪除歷史。未確認外部服務免費使用或操作授權時停止相關操作，繼續本機或唯讀工作。保留目前 Goal。

## Graphify-first Retrieval（每次任務必須執行）

1. 先讀 GRAPHIFY.md、CHECKPOINT.md、目前階段需求及 metadata；核對目標分支、HEAD 與工作區。執行 `python scripts/graphify_retrieval.py verify`，或在遠端 connector 以 source SHA 與目標 SHA 的 Compare 檢查所有白名單程式變更。純生成物、純文件不使索引過期。
2. 從 graphify-out/INDEX.md 選一至兩份相關 Markdown 局部索引，必要時用 MODULES.md 定位單一模組。先取得路徑、函式、行號、依賴、測試線索，再讀實際需要的程式片段。遠端 fetch_file 應使用 start_line/end_line。
3. 局部索引不足，執行受限動態查詢（depth 0–2、節點最多 60、輸出最多 24 KB）；無法執行時用索引或搜尋定位必要原始碼。禁止把完整 graph.json 輸入 AI、無理由遍歷整個 repo 或為了節省 Token 跳過必要檢查。
4. 若索引 stale/dirty/corrupt/legacy，重建或直接驗證相關原始碼，標明索引限制。對所有重要推論核對原始碼，對靜態依賴線索核對實際呼叫、權限、交易、業務流程、研究規格和測試。
5. 每個任務保存實際檢索紀錄：unique source files、實際交付程式行數（重複讀取累計）、索引路徑、工具呼叫、可取得 Token、耗時與目標 SHA。用 retrieval record 指令或等效工具紀錄；未知一律 null，不可將字元數當成實際 Token。遠端工作在 CHECKPOINT 或獨立檢索日誌記錄。不得將密鑰、對話原文、私人資料寫入。
6. 程式更新後核對 Graphify 自動產物、metadata 與實際受驗 SHA。生成提交／純文件提交不能當作新的程式驗收證據。

## 階段限制

Graphify 是後續所有 AI 開發工作的優先入口，但不取代實際驗證。原189、研究資料切分、Gemini 台帳、權限、正式確認及視覺門檻保持。依 2026-11-29 使用者明確授權，N3 可先行開發；N2 與 N3 獨立驗收，不得宣告 N2 完成或進入 NF。歷史 Gemini 未對帳時禁用付費研究。

## Dependency-aware document synchronization

Follow [stages/DOCUMENT_SYNC.md](stages/DOCUMENT_SYNC.md) after Graphify-first lookup and before acceptance. Use the machine-readable authority map and actual Git diff. The latest operational policy (2026-12-04) uses `--operational-check`; only exact stale-document receipt findings are advisory. Preserve all historical receipts, never fabricate or refresh them to pass CI. Strict `--final` research criteria are unchanged. Optional DLMS advisory: at development start/end use the existing Document Sync `--lifecycle-scan --lifecycle-changed --lifecycle-maintenance`; use a manual full scan periodically (initial suggestion: every ten commits) or when scope is uncertain. Inspect actual source and existing authority before editing, keep UNKNOWN and protected history, and run existing acceptance separately. This is not a new mandatory gate or an authorization to mutate. UNKNOWN never authorizes deletion. Preserve research history and budget ledger; generated Graphify publishing remains unchanged. N2/N3 gates still apply.

正式研究驗收須通過 document_sync.py --final；Draft 的一般檢查通過不代表正式文件驗收。營運上線僅在使用者明確授權特定 PR，且既有 production-release 驗證與所有一般 CI 通過時可獨立執行。保留 TEST_EVIDENCE.md 已有證據，不得改寫。

## Production deployment gate

Use the **Active policy** in [stages/DEPLOYMENT_GATE.md](stages/DEPLOYMENT_GATE.md). Vercel native Git integration is enabled for `main` only in both Vercel configuration files; the deployment workflow is read-only and requires no Vercel API token. Never follow the retired API deployment commands, enable preview deployments, use empty commits to redeploy, or bypass matching CI proof before an authorized merge. Native Git integration may deploy immediately after main changes; CI success is not provider deployment evidence. Verify the exact main SHA's provider status separately from Render, Graphify and document sync. Prior PR-specific release authorization is historical and does not authorize a new merge or deployment. N2/N3/NF and strict document acceptance remain separate.

## Repository governance and cleanup

Use the existing Graphify-first retrieval and document synchronization authority map, not a parallel graph or duplicate knowledge base. Distinguish runtime, build, dynamic/indirect dependencies, research assets and historical evidence before removing anything. UNKNOWN or missing search results are not evidence of disuse. Preserve protected files, frozen tests, migrations and research artifacts; require dependency evidence and regression tests for any proposed runtime removal. Default to development branch and pre-merge validation; do not merge main or initiate production deployments without explicit PR-specific owner authorization. Never modify production data or skip CI. Keep historical release permissions scoped to their original PR.


## 2026-12-01 — PR #14 additional retired demo assets

User-authorized retired-exclusive asset removal supersedes prior archival-only retention for verified retired assets. Preserve history through pinned commits, never rewrite it. Retain shared current data, immutable research, migrations, backups and active safety tests. See stages/RETIRED_MODEL_HISTORY.md and file-specific lifecycle/deletion records. External compatibility uncertainty remains BLOCKED. Subsequent explicit owner instruction 2026-12-01 10:10 Asia/Taipei authorizes only PR #14 operational merge after errors are fixed; the existing scoped release gate and matching CI still apply, and strict research acceptance remains separate.

## 文件單一權威維護

沿用 README 導覽、現有領域規格與 `stages/DOCUMENT_SYNC.json`。新需求先更新既有權威位置並保留穩定 ID，禁止新舊兩套權威。不要用日期或相似文字推斷可刪除；先確認 Git 固定 SHA、引用、獨有資訊、授權與保護規則。保留凍結研究、台帳、原始失敗與通過證據；GENERATED 只由既有工具生成。文件治理不能變更原始驗收門檻。

## Frontend visual acceptance

Capture the base commit before a layout change. The N3 workflow's adoption-visual job renders base and candidate with the same browser, fonts and synthetic API fixture at 320, 360, 390, 768, 1024, 1280 and 1440 px. Keep the existing live API acceptance separate. On the candidate, compare protected screenshots without updating references. Download with `gh run download RUN_ID -n playwright-evidence -D /tmp/shelter-evidence`; open the PNGs for the affected states and widths, inspect the actual layout, and record the SHA and findings in CHECKPOINT.md. Each PNG has a JSON sidecar with its route and environment.

## Repository hygiene — continuing lifecycle
Use the existing DLMS rather than a second document system. Before staging, inspect `git status --short`, run the existing lifecycle maintenance scan, and run `python scripts/document_sync.py --tracked-ignored-base origin/main` after staging. Existing tracked ignored history is a review list, not deletion permission. New disposable files are excluded through repository .gitignore and rejected by Document consistency CI if force-added. Keep screenshots, transient test reports and runtime sidecars out of Git; deterministic generated outputs use their existing owner and CI, not manually duplicated documents. Update the existing authoritative documents for impacted source changes, keep unknown references and protected evidence, and do not auto-sign reviews or change research gates. Branch cleanup requires a fresh ancestry check, open PR and external dependency check, explicit protection of research/release refs, and verified exact tips. Prefer GitHub's automatic deletion of merged PR head branches once repository settings and branch dependencies are verified. Never delete a branch with unique work or rewrite history.

The existing CI document artifact includes a read-only remote branch inventory. A merged ancestry result alone does not authorize deletion. The exact active PR28 Codex branch is eligible for the existing Graphify generated-only publisher with remote-tip/base and operational-audit checks; main remains read-only.
