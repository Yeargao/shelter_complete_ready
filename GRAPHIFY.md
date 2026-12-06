# Graphify-first Retrieval — 永久開發入口

Graphify 用於定位、檢索及縮小影響範圍，不取代原始碼、AGENTS.md、研究規格、權限檢查或 CI。固定上游 [5d962d2](https://github.com/Graphify-Labs/graphify/tree/5d962d2da8a9d8f50d632aaa8686d63dcf2450ff)，使用 `graphify extract . --code-only`，不使用 LLM。僅從 Git 已提交白名單建立隔離語料，不讀取資料庫、研究原始資料、環境檔、密鑰、私人文件或生成圖譜。

## 1. 每次新任務：先驗版本

```powershell
git status -sb
git rev-parse HEAD
python scripts/graphify_retrieval.py verify
```

metadata 的 source_sha 是實際建圖 commit；source_fingerprint 是白名單路徑與 Git blob SHA 的 deterministic SHA256，包含程式、測試、workflow 及列明的依賴設定。文件或生成物變更可保持 fresh；白名單來源內容改動為 stale；工作區未提交的相關變更為 dirty_source。舊格式 legacy_rebuild_required 必須重建。動態查詢另驗 graph SHA256，corrupt_graph 時拒絕輸出。遠端 connector 無法執行本機工具時，核對 source SHA 與目標 SHA 的 Compare；白名單程式有變更不得信任舊索引。可執行建圖則先建圖；否則直接核對所需原始碼並記錄限制。

## 2. 選最小檢索範圍

入口：`graphify-out/INDEX.md` → 選相關 topic → 必要時用 `MODULES.md` 選單一模組的 Markdown。

| 工作 | 優先 topic |
|---|---|
| Chatbot 路由與語意 | intent-router、semantic-parser、function-registry |
| Session、草案、確認 | dialogue-state、transaction-safety |
| 預算與遙測 | gemini-budget |
| 照護及衍生任務 | workflow-graph、transaction-safety |
| 研究實驗 | research-experiments |
| 前端元件與排版 | frontend-components、frontend-layout |
| Design System | design-system |
| 導覽與頁面 | navigation |
| 手機與桌面 | responsive-design |
| 互動事件 | interaction-events |
| API 介接 | frontend-backend-api |
| 瀏覽器與畫面 | browser-acceptance |

每模組頁提供用途類別、入口／符號／行號、跨模組靜態邊、修改注意事項與測試線索；前端專題另有 CSS、JSX 事件、路由及 API 的有界 lexical source locations（不是 graph edges）；並非經人工完整認證的行為契約。缺少靜態邊或測試不表示沒有依賴或測試。優先讀路徑、行號所需片段，所有重要判斷核對原始碼。禁止無理由遍歷全 repo、將 graph.json 整體送進 AI 或省略必要驗證。

模組頁另可提供 `Supplemental Python import locations`：在同一隔離白名單來源以 Python AST 找到絕對、單一模組名稱且檔名唯一的 import 語句（含函式內部 import），保留來源行號與候選雙向定位。這是額外 source lead，不是 Graphify 抽取的 edge 或已證明的 runtime import；不猜測相對、qualified 或重名模組，解析失敗亦不代表無依賴。每模組最多 32 個定位，固定 32 案 graph-only locator benchmark 不變。

## 3. 擴大查詢與讀取（本機）

```powershell
python scripts/graphify_retrieval.py query "chat_agent report" --depth 1 --limit 24
python scripts/graphify_retrieval.py query "StaffHome" --depth 2 --limit 40 --max-bytes 16000
python scripts/graphify_retrieval.py read backend/chat_intent.py 90 160
```

query 在本機讀 graph.json 並只輸出 bounded Markdown，depth 0–2、最多60節點、100邊上限（預設36）、輸出最多24KB；索引過期拒絕查詢。read 輸出指定已提交版本、白名單 regular blob 的最多300行；核對未提交程式應直接讀工作區必要片段。也可沿用上游 `graphify query "chat_intent" --budget 2000 --depth 2`。必要時在指定檔案搜尋，不限於圖譜節點。

## 4. 每個任務記錄實際檢索量

```powershell
python scripts/graphify_retrieval.py record --task N2-temporal-example --source backend/chat_intent.py:90-160 --index-read graphify-out/queries/semantic-parser.md --calls 3 --elapsed-ms 2000
```

上例數字只是命令用法，不是本次量測。記錄 unique source_files、重複累計 source_lines_delivered、實際讀取範圍、index_reads、tool_calls、tokens、elapsed_ms、revision。只有實際可取得值才傳入；未提供 tokens/calls/time 時保存 null，不估算成真值。預設 JSONL 在 Git metadata 下（不會提交），可匯總非敏感數據至 CHECKPOINT/TEST_EVIDENCE；遠端 AI connector 以等效紀錄補登。不要記錄對話原文或敏感資訊。不可宣稱從未量測的 Token 或速度節省。

## 5. 自動建圖與驗收

.github/workflows/graphify-index.yml：main 與 improve/** 的白名單來源變更觸發；各分支 concurrency 分離；build 以 read-only permissions 執行 retrieval contract tests、固定上游建圖、freshness/hash/bounded query 驗證，保存 Artifact。僅 improve/** 由 publish job 在遠端 HEAD 的來源指紋與建圖版本一致時，從最新遠端 tip 正常 fast-forward 更新生成索引；純文件提交不阻礙發布，來源程式不同則保留 Artifact 而不寫入。main 只建立 Artifact，不直接推送。自動清理已淘汰的生成 Markdown；不得清理手寫研究資料。如果來源指紋不同或 push 發生競爭，保留 Artifact，不強制推送、不覆蓋別人的提交。Graphify 生成提交不作正式業務驗收；最終整合前檢查 source_fingerprint。

本機（Python 3.12 建議）：
```powershell
python -m pip install "git+https://github.com/Graphify-Labs/graphify.git@5d962d2da8a9d8f50d632aaa8686d63dcf2450ff"
python scripts/build_graphify_index.py --output "$env:TEMP/shelter-graph-new"
python scripts/graphify_retrieval.py --index "$env:TEMP/shelter-graph-new" verify
python -m unittest discover -s tests -p test_graphify_retrieval.py -v
```

輸出目錄必須不存在。Graphify upstream README 與 [code-only 測試](https://github.com/Graphify-Labs/graphify/blob/5d962d2da8a9d8f50d632aaa8686d63dcf2450ff/tests/test_extract_code_only_cli.py) 原文「indexes code without an LLM key」。保留 GRAPH_REPORT.md 作可選總覽、graph.json 作本機動態查詢、graph.html 僅保留於 Actions Artifact（metadata.html_available 指 artifact 內是否生成，不代表 repository 有該檔）。AI 不應讀完整圖或 HTML。


文件及檔案生命週期使用 [stages/DOCUMENT_SYNC.md](stages/DOCUMENT_SYNC.md)，只讀取受影響的局部 module pages，不建立第二套圖譜。prior_graph_only 不構成最終 freshness 驗收。


## Fresh document audit

The existing Graphify build also runs the document consistency check against the actual freshly built index and publishes its registry/impact artifacts. A strict final audit is diagnostic on a development push; its exit status is logged, not promoted to final acceptance. The PR non-draft gate remains mandatory. No second graph build or publisher is introduced.

### V9 修復分支驗收

同 repo 的 main PR 亦以實際 head SHA 建立唯讀隔離圖譜，產出 artifact 並檢查文件。PR 不執行 publish；原 improve 分支的生成圖譜發布機制不變。此為部署閘門十項 CI 同版本證據補強，不降低 fresh 或 strict 條件。

## PR #12 exact-head verification and consistency diagnostics

Graphify still builds and audits on CI; the publisher now keeps an intact committed index when the indexed source fingerprint is unchanged. The generated-only commit message no longer requests skip CI. A separate non-source verification manifest can trigger all existing PR workflows on the final tree without a bot-generated moving HEAD. No acceptance criteria are relaxed. Added publication guard regression on evidence-only commit, corrupted graph and modified source. Read-only diagnostic --include-evidence now compares live and cached findings, emits limited source records without notes/photos, and fingerprints the evidence. It never repairs production or makes medical conclusions. Resource pool counts follow the same search and skill predicates as the list; daily totals derive from backend capacity/availability and assigned tasks. Latest source CI pending.

## Governance static retrieval comparison

The existing Graphify CI builds the candidate once and compares 32 fixed symbol-assisted locator questions against the exact PR base committed graph. Both graphs must pass source-fingerprint and graph-hash verification. Questions span care rules, amendment transactions, task dependencies, schema, roles, scheduling, semantic validation, budgets and tests. `tests/benchmark_graphify_governance.py` checks source definitions with AST and uses the existing bounded query; it fails if a previously located expected symbol or selected related-file lead disappears. The artifact `document-fresh-<SHA>/retrieval-comparison.json` records per-case hits, returned file counts, output bytes and diagnostic query time. This is a static proxy, not natural-language AI answer accuracy, dependency completeness, model tokens or actual AI tool/read workload. Unknown metrics remain null; no paid calls. New benchmark results pending CI.

Initial paired source 6a60af3: 31/32 symbol hits both sides; related hits 4 on both; regressions empty. Follow-up emits exact Git tracked-blob/selected source-file/line/dependency counts and aggregate static retrieval workload in the same artifact. Metrics are revision-bound; no claim of measured model-token savings.


## 2026-12-03 — failure diagnostics

A verified fresh graph remains required. The Graphify workflow collects both ordinary and strict documentation audit outputs even when the ordinary audit fails, then propagates the original nonzero result. PR static retrieval comparison runs only after graph validation succeeds, including when the ordinary audit fails. Its evidence never changes a failed document gate or enables publication; the publisher still requires successful build. PR audit uses the event's exact base SHA, matching the static comparison. The strict exit 1 remains diagnostic in this workflow; final research acceptance remains separate. The `HealthPage.tsx` JSX closing tags were normalized without changing UI logic to address partial extraction; confirm the pinned extractor's actual result in CI.

Retain the validated isolated graph as an Actions artifact even if a later review or benchmark fails; this is evidence only, not a published index. The publish job still depends on a successful build.

## PR #16 independent development checks, 2026-12-03

Callable lookup accepts the extractor's function and method labels (including the leading dot and trailing parentheses). With a path and symbol, an exact callable match ranks above a file-only match. For bounded expansion the query prefers neighbors with a known different source file before same-module neighbors. All edges still originate in the extracted graph. The fixed workload normalizes the extractor's method spelling when scoring its original expected symbol.


## 2026-12-03 — Exact-source retrieval review at 59c82f3

[Graphify build](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47088446451/job/144190692706) produced a fresh isolated graph for the exact source: 176 files, 3,088 nodes, 7,341 edges, source fingerprint 4f0f35d08a15e3ec02436a64e246973b1d46a4d044199c997142b338371c812e. Paired fixed static benchmark: 32/32 symbols before and after, 7/10 related-file leads before and after, zero regressions, returned bytes 101489→107306, returned files 290→282, median diagnostic query time 26.556→29.784 ms. This is not an observed speed or token saving; three related-file leads remain missed. Validated graph artifact [15710551280](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47088446451/artifacts/15710551280) and fresh audit [15710725368](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47088446451/artifacts/15710725368) were retained. Six source-bound ordinary document reviews failed, so build failed and publish skipped; the committed index remained bde1b382 and must not be called fresh. [Workflow](https://github.com/Yeargao/shelter_complete_ready/blob/59c82f3f9d9f05f47f21f2c746968fe89cdff73d/.github/workflows/graphify-index.yml) retains the original audit dependency, source fingerprint and normal-push publisher. No generated-file manual overwrite. Independent retrieval/impact coverage and formal review remain outstanding.


## P17 exact-branch publication candidate (2026-12-04 Asia/Taipei)

PR #17 keeps its existing read-only automatic graph build. To avoid duplicate builds on every push, the existing workflow_dispatch is extended only to refs/heads/p17/gui-local-rescheduling, not p17/**. That dispatch uses the same fixed upstream, freshness/hash validation, ordinary fresh audit, strict diagnostic and 32-case comparison. Publish still depends on the successful build; only generated index files may be written by normal push. The P17 publisher re-runs the unchanged ordinary document check against the actual fetched remote tip, matching PR17 checkpoint and current main base after the existing source freshness check. It checks main has not changed during that audit. Existing improve/** behavior and main's read-only behavior remain. A source mismatch, failed review, unexpected branch, changed base during audit or rejected fast-forward leaves no published commit. Do not dispatch while the ordinary review gate is failing merely to create additional artifacts. This is an authorized candidate branch-scope repair, not a bypass or independent approval. Exact CI and actual successful publication remain pending.


P17 dispatch publisher also downloads its own build audit, requires the same main base and build head, zero ordinary errors, verified fresh graph and nonempty retrieval comparison artifact, and unshallows Git history before historical document checks. Remote-tip audit and fast-forward guard remain. This is not evidence of a successful actual dispatch.


## 2026-12-04 — operational governance simplification
The ordinary document audit for graph build/publication uses `--operational-check`, preserving raw pending human-review diagnostics and enforcing structural and evidence integrity. Existing graph source/hash/remote-head checks, bounded P17 dispatch, normal fast-forward publication, and strict research diagnostic are unchanged. No independent Owner packet generation is required for ordinary development. See [DOCUMENT_SYNC.md](stages/DOCUMENT_SYNC.md).

## PR28 generated-index lifecycle
The existing publisher now permits the exact `codex/shelter-inference` development branch on source pushes or manual dispatch. Before a generated-only fast-forward it rechecks the actual remote tip, PR28 checkpoint, current main base and operational document audit. Main and pull requests remain read-only; no other Codex branch is writable. A failed audit or changed source/base prevents publication. The fresh graph artifact from e87a82a passed but the committed index was not refreshed because the previous publisher excluded this branch. Publication on the new candidate is not yet verified.
