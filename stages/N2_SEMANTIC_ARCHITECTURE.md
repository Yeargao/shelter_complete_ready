# N2 — Hybrid Agent 語意解析架構（實作與待完成契約）

2026-11-29；本文件不是全功能驗收證明。基線 main 945d5a3b35774aa838f5cf11b941126c80eaa969，Draft PR #6。

## 已實作：照護比較句
- 根因：chat_agent.py 的 `not cd.UNCERTAIN.search(phrase)` 排除含局部不確定詞的照護描述；shelter_chat.py 的 ask_single 在讀取意圖／Gemini 之前呼叫 chat_intent.dates，未分辨比較日期與查詢範圍。
- chat_semantic.py 的 local_comparison 僅辨識高精度改善＋未康復的斷言家族；現況不確定、否定改善、假設等不強制解讀為改善。未知且符合目前受限照護路由者才嘗試 model_selection。不是一般自然語言的完整文法。
- Schema: SemanticSelection（八類 intent、function、candidate、current_outcome_uncertain、missing_slots、uncertain_slots、time_roles）。時間 clue 必須在已去識別化原句中存在。拒絕額外鍵、非整數候選、越界候選、不合法角色、意圖不一致、缺少／不確定的關鍵欄位。abstain 不得選候選。
- Python 從資料庫取出今日本人可回報任務、使用 drafts.task、care.allowed 和規則合法結果建立候選；模型只能回傳候選序號。回傳的是建議，不建立正式回報，也不替使用者建立草案或確認。原本 canonical report 指令仍走正式驗證及確認機制。
- 模型輸入只含最少去識別化文字和任務／結果類別，不含 DB ID、姓名、Session、SQL。safe_text 目前拒絕殘留英文數字及可能敏感詞，限制部分合法日期、錯字等輸入，尚需擴充成更精細的遮罩與候選代號。
- 共用 llm_service.generate_tool、預算及 telemetry；受限路由每次一個 semantic model call，無後續模型業務執行。tests/run_mock_chatbot_experiment.py 支援新工具的 abstain 回覆；不可將 Mock 當作真模型表現。

## Function Registry
| 功能 | 狀態 | 意圖、條件、角色 | 槽位 | 寫入／確認 | 服務 |
|---|---|---|---|---|---|
| report_care_task | 已登錄，受限候選 | REPORT；caregiver；本人今日合法任務、結果合法 | candidate 必填；time_roles、uncertain_slots 選填 | 正式功能會寫入；必須確認；解析僅建議 | chat_drafts.prepare/confirm |
| abstain | Schema 保留控制值，非業務功能 | 任意未解決意圖 | candidate=null | 否／否 | 原有安全澄清 |

下一步：盤點既有 chat_agent、chat_intent、shelter_chat、care_workflows、chat_drafts、正式 API 的 QUERY/GUIDE/HYPOTHETICAL/WITHDRAW/CORRECT/CANCEL_DRAFT 等所有合法功能，登錄實際服務、角色、所需參數與安全性，不新增重複業務實作。未完成前不可宣告統一 Function Registry。必須擴充 query temporal fallback：日期錯誤不能在可安全解析時直接阻擋 Gemini；只允許原句可核驗的時間線索，Python 換算並拒絕非法日期／區間；不可用預設今天掩蓋錯誤。多意圖須辨識關係，任何寫入需獨立確認，假設與詢問不轉成寫入。支援真正缺槽位、entity 歧義、DST/FSM 上下文、話題暫停／返回及取消；不信任模型授權、時間、ID 或 confidence。所有正式交易、CAS、角色、入所期間、指派、衍生及逆向維持既有服務。直接唯讀聊天的摘要模型用途仍需評估，保留其他 Gemini 功能與測試。

## 新自然語言資料集規格（待建立／凍結）
原 v2 189 及 protocol hash 必須保留。新增最少 300 筆以真實使用情境獨立撰寫，不只改寫固定指令。分類配額：口語50、複合30、否定30、局部不確定30、日期30、省略及代名詞30、多輪切換30、隱含操作30、錯字及不完整20、跨角色20。每案記錄 id、family_id、category、role、初始業務 fixture、turns、每輪預期 intent/function/slots/missing_slots/time_roles、entity resolution、預期 DB 狀態、draft/write 許可、後續流程、安全條件。按語意家族整組分派 development/validation/held-out；凍結 hash、審查近似重複與來源；不依保留集錯誤調整程式。不冒稱外部盲測。不以目前五個新增回歸測試替代 300 個獨立案例。

## 驗收門檻
原 189、額外300、Agent regression、交易、DST、多輪、HTTP、Playwright、Migration、budget 及 fallback；保留逐像素與 DOM 幾何比較，另加聊天本身視覺驗收，不能遮掉聊天後稱全站已驗。分別統計 intent accuracy/macro-F1、function accuracy、slot F1、entity resolution accuracy、joint goal accuracy、temporal accuracy、task success、clarification accuracy、unnecessary clarification、unsafe rate、本地比例、Gemini 比例、呼叫量、Token、cost、P50/P95，標明分母及缺失。區分離線／Mock／real；B-03 未對帳時 real-gemini 禁用，不能重置預算。未滿足 N2 必要門檻不開始 N3。

## 接續實作：唯讀時間語意與候選資料集
- chat_semantic.py 新增 query_shelter registry entry／QueryTimeSelection／IndexedTimeRole；shelter_chat.py 在本地日期解析失敗後，僅合法 QUERY 進入 interpret_query_time，選擇已驗證原句 literal time candidates。Python 換算、驗證順序與 31 天範圍；非連續日期不合併，比較/觀察/計畫要求澄清；非法日期不呼叫模型。成功解析直接使用原本查詢計畫及權限，不第二次選意圖。新4 regression、Mock compatibility、79 tests 與六既有 CI 通過。不是完整 temporal parser，仍有無法抽取線索及非 QUERY 語句限制；registry 僅兩個已接入結構化語意功能。
- 新300候選及 schema validator：tests/scenarios/natural_language_v1_candidate.json、tests/natural_language_corpus.py；開發集真實 HTTP evaluator tests/run_natural_language_candidate.py，專用 GitHub Actions。180/60/60 group split，51 family，未凍結。開發集180筆全執行，intent 129/235、Macro-F1 .5970，case 71/180，function 33/60 observable；其他指標缺失，見 N-E05。不足以宣告 N2 完成。下一步只基於 development 及新獨立開發例改善；validation/held_out 等 review/freeze 後按固定協定評估。
