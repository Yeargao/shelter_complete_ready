# Graphify 永久使用入口

本索引僅用於定位程式，不取代 AGENTS.md、研究規格、原始碼或 CI。Graphify 上游固定為 [5d962d2](https://github.com/Graphify-Labs/graphify/tree/5d962d2da8a9d8f50d632aaa8686d63dcf2450ff)。官方使用 `graphify extract . --code-only`；不使用 Gemini、OpenAI 或其他 LLM。只分析 Git 已提交的白名單原始碼，跳過資料集、資料庫、模型輸出、私人文件、環境檔與生成圖譜。

## 每次接手
1. 先核對 Git、PR #4、AGENTS.md、CHECKPOINT.md 與 BLOCKERS.md。
2. 讀取 `graphify-out/metadata.json`；若 source_sha 與目標程式不同，核對差異是否僅有生成索引或報告。程式有變更則視為過期，不能信任舊索引。
3. 按任務只讀 `graphify-out/queries/` 對應小檔，再按實際路徑與行號讀原始碼。圖譜邊是靜態抽取/推論，不等同運行時業務關係或正確性。
4. `GRAPH_REPORT.md` 用於總覽，`graph.json` 用於程式查詢，`graph.html` 可在本機瀏覽器開啟（可選；大型圖可能不生成）。
5. 所有修改與測試仍依原 Goal；不得降低門檻、操作 Vercel 或正式資料庫。

## 更新
專用 workflow `.github/workflows/graphify-index.yml` 在改善分支程式變更後自動建立索引與 Artifact；只有當遠端 HEAD 未變更時，才使用一般 fast-forward push 保存生成檔案，不觸發遞迴。圖譜提交本身不算程式驗收。若分支更新或權限不足，保留 Artifact 並記錄阻礙。不得推送 main。手動 dispatch 受 GitHub 預設分支限制。

本機（Python 3.12 建議）：
```powershell
python -m pip install "git+https://github.com/Graphify-Labs/graphify.git@5d962d2da8a9d8f50d632aaa8686d63dcf2450ff"
python scripts/build_graphify_index.py --output "$env:TEMP/shelter-graph-new"
```
輸出必須為尚不存在的資料夾。查詢已保存圖譜：
```powershell
graphify query "chat_intent" --budget 2000 --depth 2
```
在 repo 根目錄執行（預設 graphify-out）。不需要把 Graphify 上游全部複製進 Shelter。若無索引或查詢不完整，直接讀取指定原始碼。

來源：[Graphify README](https://github.com/Graphify-Labs/graphify/blob/5d962d2da8a9d8f50d632aaa8686d63dcf2450ff/README.md)；[code-only 測試](https://github.com/Graphify-Labs/graphify/blob/5d962d2da8a9d8f50d632aaa8686d63dcf2450ff/tests/test_extract_code_only_cli.py)：「indexes code without an LLM key」。

## 新改善計畫分支（2026-11-29）
`improve/shelter-hybrid-ux-20261129` 從 main 945d5a3 建立。Graphify workflow 新增此分支的適用範圍，沿用既有固定版本、離線 white-list、來源 SHA 與安全 fast-forward 機制；舊改善分支仍保留。禁止 Graphify workflow 寫 main。僅來源程式一致且索引重建證據可核對後，才能以索引作定位。
