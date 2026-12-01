# Graphify 檢索量紀錄

2026-11-29：本次使用 GitHub connector，未取得完整 client-side trace 或實際模型 Token 計數。以下僅保存已知明確範圍的下限；不是整次開發的總量或前後比較。未量測值為 null。

| 任務 | 可核對原始碼範圍 | 檔案數下限 | 行數下限（重複計入） | 範圍 fetch 次數下限 |
|---|---|---:|---:|---:|
| Graphify 索引建置 | scripts/build_graphify_index.py:1–180 | 1 | 180 | 1 |
| N2 唯讀時間語意 | backend/chat_intent.py:1–165、165–315；backend/shelter_chat.py:240–347；backend/chat_agent.py:310–451 | 3 | 566 | 4 |
| 新語料及 HTTP 評估 | tests/run_hybrid_scenarios.py:1–190；tests/test_agent_live_api.py:1–115；tests/test_chat_report_drafts.py:650–720；backend/chat_agent.py:1030–1120；backend/chat_drafts.py:1–55 | 5 | 522 | 5 |

各任務完整 unique files、總讀取行數、總工具呼叫、實際 AI Token、任務耗時均未完整量測（null）。另有讀取 metadata、topic、source 及驗收紀錄；工具亦曾為完整檔案覆寫在 connector 內取得檔案，這不等於全文傳入模型。未將完整 graph.json 或 graph.html 送入 AI 上下文。

後續每次開始任務依 GRAPHIFY.md 執行 verify，記錄實際選讀索引、source ranges、tool calls、tokens（若平台可取得）與 elapsed time，使用 scripts/graphify_retrieval.py record；未知量保持 null。要宣稱減少工作量，應以相同任務、相同程式基線、相同安全與測試條件配對比較，不把生成圖譜 Token=0 誤作 AI 開發 Token=0。

本次受驗程式：0d1cad0a531b0b009bdbdb99c81bd7a63ac91c62。Graphify 141 source files、1877 nodes、4558 edges、16 topics；這是索引規模，不是 AI 閱讀量。

## 2026-12-01 governance paired static benchmark

32 fixed representative questions with fixed symbol-assisted query strings and checked source targets are defined in `tests/benchmark_graphify_governance.py`. Compare exact PR base graph and freshly built candidate using identical depth/limit/edge/byte bounds; verify both source fingerprints and graph hashes. Per-case localization, selected related-file coverage, returned-file count, output bytes, diagnostic time, and regressions are emitted to the existing Graphify document artifact. This is not an AI model run, so actual Context Token, AI calls, AI reading and correctness of natural-language answers remain null/unmeasured. Initial results pending; no savings claim.

Initial actual run 46552004329 (source 6a60af3): 31/32 symbols located before and after, 4 related-file leads on both, regressions []. Next run prints aggregate bytes/files/query time and same-definition source lines, dependency and file counts. Query latency is runner diagnostic and not human/AI task time.

Actual source 8cb81b3 / run 46552392140: 31/32 symbol-assisted hits both sides, 4/10 related-file leads both; missed case 31 (amendment acceptance test), zero regressions; 104662→104602 output bytes, summed returned file counts 254→255, query median 24.495→25.0145 ms. No demonstrated speed improvement. Model tokens, AI tool calls, actual read files and answer/impact correctness remain null. Graphify source fingerprint 1e421fab799f1c5e220391e014f4e0c1ea3ff39d40e6d00e36e6a5aec4be7f5b, 186 files/2825 nodes/6766 edges. Source and graph hashes verified in CI; no full graph delivered.
