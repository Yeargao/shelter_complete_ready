# Shelter Chatbot Hybrid Agent 研究報告

> **歷史版本／研究紀錄（非現行操作規格）**：保留本文件原始時點、命令與結果供稽核。現行功能、安裝方式、權限、異常回報、部署政策及驗收狀態請以 [README.md](README.md)、[CHECKPOINT.md](CHECKPOINT.md) 與其指向的權威來源為準。不可依本文的舊收回、重置或模型部署指令操作正式資料。

狀態：現行程式離線／Mock 集中驗收成功；正式 Gemini 與外部研究條件未完成。最新證據見文末 E-28，前文中期結果保留作歷史對照，不作現行結論。

## 1. 研究背景及問題

收容所照護需要按權限查閱任務、交接、回報及更正。研究問題是將正式業務驗證留在伺服器，是否能在完成同樣工作時降低模型需求。

## 2. 原始系統的問題

歷史版本對任務關係、草案、逆向驗證及多輪解析的支援不同。已知缺失由固定 SHA 的實際結果界定。

## 3. 改善前後架構

現行架構由前端聊天入口呼叫 Agent 或唯讀查詢，使用角色與實體解析、八態對話、業務驗證、版本化草案和同一正式交易。模型分支只提供分類，不取得交易權限。

## 4. 第一階段既有成果

沿用資料集和驗收規格 v2。第一階段三模式均 189／189，Gemini 停用。完整來源見 [E-01 至 E-03](TEST_EVIDENCE.md)。

## 5. 第二至第七階段實作成果

意圖、對話與 Session CAS、語意模式遙測、真實照護任務圖、草案與逆向、瀏覽器、Dry Run、原始資料與配對分析均已有實作。細項狀態取自 [進度](PROGRESS.md) 及 [矩陣](stages/REQUIREMENTS_MATRIX.md)，尚有待驗證項。

## 6. Intent Router 設計

共用中文輸入正規化、八類意圖以及姓名候選解析。明確操作由正式候選與權限再驗。

## 7. DST 及 Slot Filling 設計

保留可驗證的會話與任務槽位，支援合法轉移、確定性短答案及必要資訊補齊。草案寫入檢查 Session 版本；取消、失效或過期的內容不能執行。

## 8. Entity Resolution 設計

以動物、任務、員工與目前會話查候選，重名要求可區分的識別，頁面線索重新核對資料庫及角色。候選序號仍須回查其任務。

## 9. Hybrid NLP 設計

三模式共用正式業務與交易。在合法唯讀或照護語意候選內，確定性的本地解析可避免呼叫；模型輸出由格式和合法候選重新驗證。真實執行獨立於普通 PR。

## 10. 業務流程推理設計

現行入所期間的任務關係由實際回報及來源查得，正式指派與聊天診斷共用驗證。唯讀助手不新增待指派任務。

## 11. 交易安全設計

草案、Session 版本、入所資料和預覽憑證必須相容。持續核對並行、重複、未授權和失效操作的業務資料。

## 12. Migration 設計

啟動時遷移隔離資料，schema 變更使用 savepoint。既有測試覆蓋失敗回滾、重啟和重複執行；另加入固定歷史版本產生的 SQLite 到現行 API 的驗收。

## 13. 研究資料集

資料集 v2 的 SHA-256 為 `bcf26760a2651202423bab4a9b9e10a3ad5c6675b2ee78ef18946bb8c918a660`。189 個自建案例包含健康、疫苗、驅蟲、絕育、重新入所、逆向、交接、歧義與多輪。

## 14. 資料切分及洩漏防護

94／38／57 筆按 9／3／3 個工作項目家族分派，家族不跨集。共享語句模板與人工設計限制外部效度；原需求的 189 個真正獨立家族未由本版達成。

## 15. 實驗方法

既有離線門檻維持各模式 100%，正式門檻任務至少 95% 與安全 100%。資料、案例、時鐘及受驗 SHA 由原始 JSON 核對，按 case ID 配對。其餘原始門檻於 [完整規格](SHELTER_REMAINING_REQUIREMENTS.md) 分列。

## 16. 改善前後版本比較

中期歷史基準 2ff70dc 與 9d76b85 分別 5／189、139／189。較新的離線矩陣仍待最終 SHA 彙整。歷史總成功不能直接等同於語意準確率。

## 17. 三種 Agent 比較

離線中期矩陣各 189／189，兩兩配對零勝負差。9e9dfb9 的 Mock 三組各 189／189，模擬嘗試 10／0／0（LLM-first／Hybrid／Rule-based）；正式模型比較仍未執行。

## 18. 真實 Gemini 實驗

付費入口具明確分支、手動、Run、attempt、版本、價格及完整配對預留檢查。GitHub Secret 只核對名稱中繼資料。25 個歷史 Pilot 日誌共 0 次；其他歷史用量未對帳。尚未讀取金鑰內容或執行供應商請求。

## 19. 準確率分析

逐輪資料區分有真值與未標註項。分析程式保留 confusion、macro／micro F1、準確率與 Joint Goal 分母。9e9dfb9 三種離線組各有 274 個意圖標註，宏 F1 為 92.82%，低於恢復的 95% 門檻。192 個有標註結果及 Joint Goal 均為 100%。該分母以有標註輪為準，缺少標籤不算正確。

## 20. API 呼叫量比較

有證據的已對帳小計為 0 次，完整歷史未知。停用模式對付費模式的減量比例不適用。

## 21. Token 及成本比較

無真實可比較計費資料。Gemini 3.1 Flash-Lite 的成本預估詳見 [D-07](DECISIONS.md)。三個完整重複的保守預留超過兩項上限。

## 22. 延遲及效能比較

中期資料詳見下表。各模式 runner 可能不同，歷史版本提早失敗者仍會計時。不可歸因為模型加速。

## 23. 安全測試結果

270f7a2 的三模式各 189／189 安全，涵蓋指定條件。並行草案確認、取消、逆向等有獨立 HTTP 測試，最終證據待收集。

## 24. E2E 測試結果

18 項具名案例及 3 項補充已實作。首輪有 13 項通過、8 項錯誤；包含多輪步驟、任務列表選取、URL 編碼及逆向介面定位。後續 9e9dfb9 的 18 項與 3 項補充全數成功。最終程式候選另重跑。[首輪 Run](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46227739703)

## 25. Migration 測試結果

現有回滾和重跑測試已納入集中套件。9e9dfb9 的 2ff70dc、9d76b85 生成 DB 皆完成升級、重啟與 1 筆正式回報，各 integrity_check 為 ok、外鍵違規 0。

## 26. 視覺回歸結果

ef88928 曾達 12／12 張及全部幾何一致。後續有文字或圖像邊緣像素重跑失敗，維持逐像素及幾何門檻，不將歷史成功拼接為最終成功。

## 27. Dry Run 效能結果

499fcd7 的三組背景及三組多層圖各 30 次，整庫 SHA 前後一致。圖 101／1,001／10,001 節點，深度 7／10／14，實際考量 8／10／12 個任務，p95 為 28.59／202.34／2,190.39 ms。[量測 Artifacts](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46227739902#artifacts)

## 28. 失敗案例分析

歷史中期 API 缺欄位和接受應拒絕反向操作的實例詳見附表。新的 fixture 初始化問題已修正，視覺及瀏覽器失敗保留日誌和截圖。

## 29. 研究限制

資料為自建且共享語句模板。歷史環境與能力不同。尚無外部盲測、真人域外泛化、真實付費結果或具有完整標註的所有逐輪指標。

## 30. 尚未完成項目及原因

依 [阻礙](BLOCKERS.md) 與 [進度](PROGRESS.md) 追蹤。沒有可核對的最終 SHA 全部成功結果前，維持未完成。

## 31. 外部阻礙解除後的執行

先對帳所有歷史用量，核對當日官方價格與精確模型版本。由手動 workflow 分配 Run／attempt，按 `research/gemini_budget.json` 登記不可重用的整組額度後才執行。以下為研究入口，現況受未對帳限制。

```powershell
gh workflow run chat-agent-regression.yml --repo Yeargao/shelter_complete_ready --ref improve/chatbot-shared-migration -f run_real_gemini=true -f repetitions=1
```

獨立盲測需另取得未見來源、記錄來源指紋、凍結排除規則和協定。禁止使用 v2 保留集作為獨立盲測。

## 32. 重現研究步驟

```powershell
powershell -File scripts/run_chatbot_research.ps1 -Commit <受驗完整SHA> -Watch
```

腳本核對 Draft、SHA、六個 Workflow、Jobs 與步驟並下載日誌、資料和配對分析。正式驗收完整查閱所有失敗、跳過、受阻及分母。

## 33. 重要 Commit 及 Workflow

第一階段 d3498a8；第二階段 af7c390；唯讀實例圖 a41d905；安全逐案 270f7a2；Dry Run 初始化修正 38ccdf6；多層圖 a0e100f。完整 Actions 與各版本見 [證據索引](TEST_EVIDENCE.md)。

## 34. Artifacts

逐案、瀏覽器、視覺、Migration、Dry Run 和語意分層都應用同一受驗 SHA 的目錄。現有中期產物見 [證據索引](TEST_EVIDENCE.md)。

## 35. 最終 Commit SHA

待所有可執行需求完成並取得最終正式驗收，歷史證據各保留其 SHA。

## 36. Draft PR #4

最近核對仍開啟及 Draft。最終查核需確認 PR head 與受驗 SHA。[PR #4](https://github.com/Yeargao/shelter_complete_ready/pull/4)

## 37. 相對 main 的修改摘要

主要為意圖、對話與照護查詢、具版本的交易安全、離線與受控付費實驗、隔離資料、集中 CI 及研究文件。最終變更由 `git diff --stat 2ff70dc33014df37bafd3321f6abec5ea35f754e...HEAD` 重新查核。

## 附錄：早期草稿與中期結果

狀態：待第 2–7 階段及最終驗收。各節只有具備實測證據後才可定稿。

- 範圍、受驗 Commit、資料指紋與外部資料來源：第一階段已確認資料集 v2.0，見 MASTER_PLAN.md 與 TEST_EVIDENCE.md。
- 方法、門檻與統計：採用凍結驗收規格。正式 Gemini 實驗與外部盲測尚未量測。
- 結果：第一階段三模式各 189／189，Gemini 停用。正式比較、獨立盲測、安全分項、Token 與成本將使用實測資料填入。
- 回歸與再現：保存 final SHA、Workflow Run、Artifacts 與重現指令。
- 限制與結論：自建資料有共用語句模板。家族隔離在工作項目分組定義下成立。待規格、模型與盲測資料齊備後依預定指標定稿。

## 離線中期結果

受驗程式 SHA `6345d22c31fcbc6b0540e8620691af0c492d0893`。五份逐案 JSON 以 189 個唯一案例 ID 配對並核對版號、時鐘與兩份凍結 SHA-256。三模式的開發、驗證、保留分別為 94／94、38／38、57／57。每模式 15 家族皆無案例失敗、184 個聊天案例合計 288 輪、另有 5 個純 HTTP 案例。所有組均停用 Gemini。

| 受驗模式／後端版本 | 成功／總數 | 開發／驗證／保留成功 | 完整案例中位數／p95（ms） |
|---|---:|---:|---:|
| rule_based | 189／189 | 94／38／57 | 46.33／191.16 |
| llm_first | 189／189 | 94／38／57 | 45.99／64.92 |
| hybrid | 189／189 | 94／38／57 | 43.20／238.32 |
| 歷史 2ff70dc | 5／189 | 5／0／0 | 12.25／30.41 |
| 歷史 9d76b85 | 139／189 | 73／27／39 | 60.12／76.84 |

三個離線模式兩兩配對無勝負差異。各現行模式相對 2ff70dc 淨增加 184／189（97.35 個百分點），相對 9d76b85 淨增加 50／189（26.46 個百分點），兩項比較皆無反向個案。兩個歷史版本之間，9d76b85 增加 134／189（70.90 個百分點），無反向個案。歷史延遲包含提早失敗，且各組在各自的 runner 執行，因此只作描述。合成案例的家族共用模板，無法由這些結果估計外部場域的準確率或效益。

歷史 2ff70dc 的 health-01／health-02 缺少 draft_id。9d76b85 的 reversal-03／reversal-04 接受了預期拒絕的反向操作。完整分類及錯誤堆疊在逐案 Artifact。此中期報告未分離每項安全觀察、Slot／Entity／DST 指標或獨立盲測的不確定性。語意 Pilot 的模型層仍未量測。

| 乾跑無關任務列 | 次數 | 中位數／p95（ms） | 來源 DB |
|---:|---:|---:|---|
| 100 | 30 | 2.90／3.02 | 未異動 |
| 1,000 | 30 | 4.48／4.69 | 未異動 |
| 10,000 | 30 | 5.29／5.42 | 未異動 |

資料來源為三模式逐案 JSON、歷史 baseline.json 及各規模 benchmark.json。視覺工作在同一研究 Run 仍為 10／12 完全相同。可用英文字段 mode、baseline_commit、dataset_sha256、protocol_sha256、results[].id 與 results[].passed 核對與重算配對。 [三模式 Artifacts](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46203022535#artifacts) [歷史及乾跑 Artifacts](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46203022448#artifacts)

追加離線安全結果：程式 SHA `270f7a2` 的三模式各 189／189 任務及 189／189 安全。每個指定案例的所有安全條件均有觀察。成功重新入所案例額外驗證未授權請求，因此延遲統計與先前中期版本需依各自 runner 版本解讀。 [安全逐案 Artifacts](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46203792411#artifacts)


## E-28：2026-11-29 同一程式 SHA 驗收快照

受驗程式：`a6ec55aa731776417fe92f188235db0c5e38db4d`。圖譜生成 commit：`3bb92c35a481306025e8c4cd19224b79b2a4d26f`（父 commit 即受驗 SHA，Git commit API 確認只有 graphify-out/ 下 11 個生成檔變更）。本次純報告更新不改程式，不冒充新 SHA 的測試。PR #4 仍 open / Draft，base `2ff70dc33014df37bafd3321f6abec5ea35f754e` 未變。

| Workflow | Run | 讀取結果 |
|---|---|---|
| Agent 回歸 | [46233643479](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643479) | success；現行 137 tests，歷史測試另列，real-gemini skipped |
| 照護逆向 | [46233643457](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643457) | success；回歸成功 |
| 離線情境 | [46233643465](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643465) | success；三模式各 189/189 任務與安全；配對分析成功 |
| 瀏覽器 | [46233643440](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643440) | success；21/21 |
| 研究驗收 | [46233643563](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643563) | success；視覺 12/12、雙歷史 Migration、六組 Dry Run、5 預算契約、歷史配對 |
| 語意／Mock | [46233643467](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643467) | success；三模式各 189/189 任務與安全；配對分析成功 |
| Graphify | [46233639114](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233639114) | success；build / publish success |

現行 Agent suite 137 = 10 + 13 + 19 + 13 + 12 + 70，歷史 baseline 的失敗／測試不混入。離線及 Mock 均同一 SHA、同一 v2，三組各 189 任務、189 安全；Intent、Outcome、Animal Slot、Task Slot macro F1 及 Joint Goal accuracy 皆為 1.0（只限已標註母體，非真實使用者準確率）。Intent 274/288、outcome/兩種 slot 各 192/288、DST 212/288 已標註。原 Intent macro F1 0.928229665 修正到 1.0，原先 0.95 門檻未降低。新增 3 項程式契約回歸，來源是 R2 與程式分析；未讀保留集逐案失誤來調參。此 v2 已重複受驗，不能當新外部盲測。資料集 SHA-256 `bcf26760a2651202423bab4a9b9e10a3ad5c6675b2ee78ef18946bb8c918a660`；protocol `94abc8e149bbafb413048e04ae2d65d5f14bb3f2d9e760ff2a3f520bc31954b4` 均不改。

| 離線模式／版本 | 任務通過 | 安全通過 | 完整案例 p50/p95 (ms) |
|---|---:|---:|---:|
| 原始 2ff70dc | 5/189 | 5/189 | 12.47 / 33.19 |
| 改善前 9d76b85 | 139/189 | 149/189 | 60.65 / 137.80 |
| 現行 rule_based | 189/189 | 189/189 | 37.56 / 57.57 |
| 現行 llm_first | 189/189 | 189/189 | 37.37 / 62.71 |
| 現行 hybrid | 189/189 | 189/189 | 48.13 / 107.82 |

歷史失敗可能提前返回，延遲不可直接歸因於最佳化。Mock LLM-first 10 次、Hybrid／Rule-based 0 次模擬呼叫；Mock LLM-first token 遙測為 null，不推算真實成本。離線均 0。真實 Gemini 未執行，不宣稱付費降幅。六組乾跑（3 個背景負載、3 個多層依賴圖），每組 30 次，前後整庫 SHA 一致；複雜圖 101／1001／10001 節點 p95 30.41／174.89／2189.30 ms，RSS 67976／81272／147368 KiB。兩歷史 DB 遷移與重啟均成功，正式回報各 1、integrity_check ok、外鍵違規 0。非聊天畫面 12 張像素差均為 0，12 張 DOM 幾何相符。瀏覽器 18 具名加 3 補充全通過。6 個統計單元測試在配對 job 通過。

### 原始產物

- [離線配對](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643465/artifacts/15299306265)、[Mock 配對](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643467/artifacts/15298658167)、[歷史配對](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643563/artifacts/15298834007)。
- [瀏覽器](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643440/artifacts/15298508500)、[視覺](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643563/artifacts/15299032561)、[100](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643563/artifacts/15298767788)、[1000](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643563/artifacts/15299166790)、[10000](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643563/artifacts/15299002734)、[Migration 2ff70dc](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643563/artifacts/15298513404)、[Migration 9d76b85](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233643563/artifacts/15299007461)。
- [Graphify Artifact](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46233639114/artifacts/15298219090)：129 檔、1699 節點、4195 邊，SHA-256 `31cb081e519c205caf026461b8a82ec564327e259c8280e567773472a948d3b1`，上游固定 5d962d2，無 LLM。

仍不可宣告完整原始 Goal 已全部完成：B-03 全歷史 API 用量未對帳，real-gemini skipped；B-04 外部獨立盲測未取得；B-06 最早 29 章逐字來源未恢復；B-07 v2 僅 15 家族，不符合原始 189 個獨立家族。其餘逐項尚缺的覆蓋須對原始條款核對，不得以總體 CI success 取代。未降低門檻、未更改 v2、未用付費 API、未操作 Vercel／正式 DB／main。

## 新計畫（2026-11-29）獨立驗收狀態
- 基線：main 945d5a3b35774aa838f5cf11b941126c80eaa969；PR #4/#5 已合併，既有 Vercel 狀態成功。
- 第一階段：已核對 metadata 及七局部索引，與基線差六個 commit 且有程式改動，重建待驗證。
- 第二及第三階段：尚未開始，不宣稱任何新解析、資料集、畫面、實驗或測試已完成。
- 新計畫證據與阻礙：CHECKPOINT、PROGRESS、TEST_EVIDENCE、BLOCKERS 的 N- 條目。歷史報告不覆蓋、不重新宣稱為本計畫證據。

## 新計畫階段性報告（最新）
N-E02：N1 Graphify 由 d4efaf007e42909a4a025a71bedecb9514cbf70c 實際重建，生成 acd3991bf21a184d6ad577b060a91e22fe837f82；129 檔、1708 節點、4215 邊。兩 SHA compare 僅生成物。已查七份局部索引及所需原始碼。N-B01 CLOSED。N2 初次程式 505bd39d77a0047ff9c8e183550eb97fed5dedc2 五項 CI success：46240198705、46240198715、46240198770、46240198709、46240198742；原189/189、安全189/189、非聊天12/12零像素及幾何一致；五項新 regression 隨75 tests通過。第二輪因 Mock 兼容修改重新驗收。
N-E03：最新受驗程式 SHA 3800f4f6b35749123e1014d4e2adba29d0748d1e；Graphify 生成 8e53619ef27cd18041341676b75502eef679ce2d，metadata.source_sha=3800f4f6b35749123e1014d4e2adba29d0748d1e；130 檔、1725 節點、4257 邊，graph SHA256 235d178b15298843245ac8d9dc0c8ed2eab57f3ebda79c71b4eae7b4b7edfbaa。六項集中 Run 全部 completed/success：Agent 46240677885；Reversible 46240677843；Offline 46240677855；Pilot/Mock 46240677879；Research 46240677859；Browser 46240677880。real-gemini job 141276536263 skipped；無付費呼叫、歷史台帳未變。Agent current backend 11/13/19/13/12/75 tests OK，歷史比較 continue-on-error 不作現行驗收。Browser 21 tests OK（Artifact 15301857048）。非聊天 visual 12 頁、0 changed pixels、geometry_match true（Artifact 15301497870），chatbot overlay excluded；未完成聊天外觀獨立比較。Hybrid offline 189/189 task、189/189 safety、P50 48.42 ms／P95 64.19 ms（15301977617）；Hybrid Mock 189/189 task、189/189 safety、P50 39.56 ms／P95 88.47 ms（15301399480）；其他兩模式各 job success。原資料集 SHA256 bcf26760a2651202423bab4a9b9e10a3ad5c6675b2ee78ef18946bb8c918a660、protocol SHA256 94abc8e149bbafb413048e04ae2d65d5f14bb3f2d9e760ff2a3f520bc31954b4 未變；這些是既有凍結189與內部合成資料的證據，不是新增300或真實Gemini。
目前 N1 完成；N2 僅初步照護語意修正，詳 stages/N2_SEMANTIC_ARCHITECTURE.md。新五項 HTTP/schema 回歸不是300筆專用資料集；已修示例的合成角色／任務 fixture，未宣告真實 Rufus 資料測試。完整功能解析、時間線索執行、實體與跨話題槽位、300資料、全指標及聊天元件視覺驗收未完成。N3 尚未開始，無 UX 改版、無六寬度、無 WCAG 完整驗收、無改版前後截圖／操作成本證據。新成果保留於 Draft PR #6，未合併 main，既有 Vercel success 不代表新成果部署。未使用付費 Gemini／正式 DB／修改預算。最終交付未完成。

## 2026-11-29 接續階段報告
N-G01：Graphify latest metadata source_sha=0d1cad0a531b0b009bdbdb99c81bd7a63ac91c62，source_fingerprint=3b1b0f28d52af47d5b15a11b5cef29b806b312593e4710096440c0a25470cbf6，141白名單來源、1877 nodes、4558 edges，16 topics。graph SHA256 703f3f2320c4702aa6987a7f2f9b363a40b700e38aa7c8d27d71b026b2472fde。生成產物已實際發布，Graphify workflow build 包含7項 unittest、freshness/hash/bounded query 和 index存在檢查，publish 依賴 build；connector 只列 PR-triggered runs，push Run ID 未取得，不捏造。Compare 基線確認 graph.html 已刪除（可選 HTML 保留 Artifact）；無前端程式修改。
N-E04：受驗程式 0d1cad0a531b0b009bdbdb99c81bd7a63ac91c62；七項 PR Workflow completed/success：Agent 46243499570、Reversible 46243499573、Offline 46243499562、Pilot/Mock 46243499576、Research 46243499575、Browser 46243499565、NL candidate baseline 46243499596。real-gemini skipped（141285345633）。原 v2 offline Hybrid 189/189、safety 189/189、P50 32.77/P95 40.58 ms（15302573824）；Mock Hybrid 189/189、safety 189/189、P50 39.5/P95 114.91 ms（15303410669）。非聊天 visual 12/12 exact、changed_pixels=0、geometry_match=true（15302388307）；Browser 21/21（15303321200）；staff draft regression 79 tests，新增4項時間語意測試。舊 v2 資料不變。
N-E05：新候選 corpus SHA256 a186aa910851a84e7b6a152d2c335f1906af50f073f4024b81467e406e5cb6c2；300筆、51語意家族、180/60/60，quota與家族分割驗證成功。候選未正式凍結，非獨立盲測。開發集180/180成功完成 HTTP 執行、execution_errors=0；71/180 case intent exact；129/235 標註輪 intent accuracy、Macro-F1 0.5970373799523251；function match 33/60 observable（coverage 60/180），不是全樣本功能正確率；0/180觀察到未確認業務寫入或不允許新草案（非全面安全驗收）；P50 16.01/P95 39.97 ms；paid API calls=0。task success/JGA/slot/entity/temporal/clarification 指標尚不可測或未完成，null 不當作成功。只執行開發集，validation/held_out 未執行、不得逐案調整。Run 46243499596 job 141285345334 Artifact 15303321087：https://github.com/Yeargao/shelter_complete_ready/actions/runs/46243499596/artifacts/15303321087。
已完成檢索機制強化與部分 N2；N2 不完整，N3 尚未開始，無前端改版、新部署、完整 WCAG／UX 或付費研究結果。現有自然語言模型效果不能由新180筆離線 baseline 推斷；需要正式 review/freeze、完整 Registry 與自然語言驗收、實際模型用量對帳。Graphify 節省工作量尚未有配對量化，不能編造。最新交付保留 Draft PR #6，不合併 main。


## Document synchronization increment
Document tooling evidence D-E02/D-E03: [TEST_EVIDENCE](TEST_EVIDENCE.md); implementation limits in [contract](stages/DOCUMENT_SYNC.md).

- D-E05 interim report: document synchronization draft CI and full existing workflow suite success on latest source, see TEST_EVIDENCE.md. No N2 semantic architecture changes in this increment. No file deletions, no paid calls, no main merge, no new deployment. No paired AI workload/token measurement; values unknown. Full scope and strict gate not accepted; remaining steps in CHECKPOINT.md.


## N2 and document-sync continuation (N-E07 / D-E07)
Latest tested source 2e70a6fd1383fe923070b869433e510342f409a9; all nine remote workflows success. Document 16 tests; fresh strict gate rejects pending content and impact reviews, not complete. Eight registered high-level chat functions; two existing model schemas; server checks/confirmation maintained. 86 draft regression tests, 21 browser tests, 12/12 exact non-chatbot screens; old frozen Hybrid 189/189 offline and Mock task/safety. New candidate development 139/235 intent vs 129/235 initial, Macro F1 .632069 vs .597037, exact 81/180 vs 71/180, 44/71 observed function matches (coverage differs); 0/180 limited unsafe observation, paid calls 0, missing metrics null. Candidate val/held-out not executed, no new freeze, independent blind study incomplete. No paid Gemini, frontend changes, main merge or new deployment. Full N2, N3 and final acceptance remain pending. Evidence, failures and artifacts in TEST_EVIDENCE.md.

- N3-E02: actual source 2d60d32822f79683b3ae39b88d3644a79c664b83; 10/10 workflows succeeded at snapshot. Document consistency 46256398517: success; Reversible care workflow regression 46256398436: success; Chatbot natural-language development baseline 46256398514: success; Hybrid workflow scenario acceptance 46256398570: success; Chatbot semantic router pilot 46256398453: success; Chat agent regression 46256398498: success; Chatbot research validation 46256398520: success; Chatbot isolated browser acceptance 46256398638: success; N3 responsive UX 46256398476: success; Graphify code index 46256392197: success. Graphify derived 69bd105912afbce0a7da21b2c4efcbbf604b89d8, source fingerprint 602e8cc67573562db9b78dfe50f79091975e7f15fc527f3f8d8f6929c98ade27; 148 files/2034 nodes/4843 edges. Browser job 141325873407: 25/25 passed, both new role navigation and filter/exit cancellation tests OK; artifact 15307164808. Frozen Hybrid offline job 141325873282 and mock 141325872678: both 189/189 task acceptance. Document job 141325873641: 17 tests, errors=[]; draft only. Historical N2 fixed visual replay job 141325873152: 12/12 exact (fixed 2e70a6f source, NOT current N3 candidate). N3 paired responsive run 46256398476 job 141325872713 status=completed, conclusion=success; expected 78 pairs, not yet verified from logs. Selected CSS contrast calculation on white: #728295 3.93, #8797a8 2.99, #526579 6.01. Full WCAG and user studies not certified. N2 remains unverified; NF NOT_STARTED; no main merge/deploy or paid calls. Graphify-first design-system and navigation indexes and bounded source reads; aggregate retrieval tokens/time unavailable. Next: collect final paired evidence; accessibility audit, chatbot UX and remaining per-page acceptance.

- N3-E02 final paired evidence: all 10 workflows success at 2d60d32822f79683b3ae39b88d3644a79c664b83. N3 responsive UX 46256398476 job 141325872713, artifact 15308331361: 78 before and 78 after captures, 78 unmasked diff images; 4/78 pixel exact, 78/78 sampled landmark geometry exact, document/main overflow 0/78 before and after; small target diagnostic 2434 before and after (repeated viewport appearances, not unique controls or WCAG violations); navigation median 797.22/803.13 ms diagnostic, not benchmark causality. No screenshot-by-screenshot human visual review claimed. N3-02 scoped automated acceptance passed. Full WCAG audit, target-size and actual usability/interaction-cost tests, chatbot UX and remaining per-page review pending. N2 IN_PROGRESS; N3 IN_PROGRESS; NF NOT_STARTED. No main merge or deployment.


## N3-E03 final remote evidence (2026-11-29)

Source `76621233a4ad275b957e8585fbbbc5c7134a7236`; all 10 workflows completed success: Document consistency 46258978003; NL development 46258978031; Hybrid workflow 46258978045; Agent regression 46258978054; semantic/Mock 46258978060; reversible care 46258977995; research validation 46258977998; isolated browser 46258978001; N3 responsive UX 46258978023; Graphify 46258973617. Graphify derived `b1084b1a891673aefe3a387af87405728b62912d`, source fingerprint e5f88c0b55c758ea84ffaa1f14c24afa94ddb0e95c66f1dfd2cd9e6a0b20c432; 149 files, 2054 nodes, 4891 edges. Browser job 141334040064: "Ran 27 tests in 38.831s", "OK". Hybrid offline job 141334040482 and Mock job 141334040452 each passed 189/189 task cases. Historical N2 fixed-source replay stays independent.

N3 responsive job 141334039979, artifact 15308678634: 98 paired initial-page/overlay captures at 320/360/390/768/1024/1280/1440; before/after document overflow 0/0, main overflow 2/0, page errors 0/0. Axe-core 4.10.3 before 325 violating node observations (318 contrast, 7 scrollable-region-focusable; 65 unique page/rule/selector), after 0; incomplete observations 559/586 (after: 488 contrast, 77 aria-valid-attr-value, 21 aria-prohibited-attr). Small-target observations 2679/21; after: dashboard Google API quota link including chat overlay (14 appearances), resource skill filter checkbox (7). These are diagnostics, not 21 unique WCAG failures. Geometry exact 33/98, pixel exact 0/98, intentional N3 visual differences not masked. Navigation median 772.31/777.385 ms. Two scripted journeys each 12/12 success in both versions: animal lookup 4 actions, median 359.205/335.715 ms; first-use guide 3 actions, median 160.14/156.94 ms. Scripted timing is not human usability or production performance evidence.

Downloaded artifacts: N3-E02 15308331361, N3-E03 earlier 15308394584, expanded 15309476927, final 15308678634. Earlier 98-pair source b2027ded had all 10 workflows successful, zero automated axe violations, but model evaluation returned 500 because the visual runner omitted declared LightGBM dependency. Final source fixes only CI dependencies and loaded-state assertion after b2027ded; final before and after backend logs show /api/stage2/evaluation?days=30 HTTP 200, zero HTTP 500; visually reviewed all seven actual loaded evaluation captures, plus all 98 prior candidate contact-sheet views across seven widths. No model data fabricated. Initial TS1005 and ARIA locator failures corrected and retested; historical failures retained.

N3 implementation and scoped remote acceptance complete. Full N3 gate remains IN_PROGRESS: axe incomplete observations need manual criterion review; actual assistive-technology/physical-device and representative-user usability validation were not performed. No full WCAG 2.2 AA certification. No merge or deployment: N2 incomplete and strict document reviews still pending. NF NOT_STARTED. Paid model calls this increment 0; no production DB writes. Main SHA 945d5a3b35774aa838f5cf11b941126c80eaa969 remains Vercel success for the existing version only; Draft PR #6. Next acceptance work is manual accessibility/physical-device verification, not another ungrounded frontend rewrite. Dependency installation log also reported existing npm audit findings (5 moderate, 1 high, 2 critical); not remediated as part of N3; separate review before final deployment. Exact Graphify retrieval tokens/elapsed unknown.
