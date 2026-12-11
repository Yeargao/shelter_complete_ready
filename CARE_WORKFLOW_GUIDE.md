# 四大動物照護流程與新手 Chatbot 操作規格

## 共同操作

員工登入 → 照護人員工作台 → 個人日曆選擇日期 → 找到對應動物及任務。以下回報皆以已指派且到達可回報日期、實際完成工作為前提。

管理者登入 → 資源配置 → 待指派任務池 → 衍生任務 → 選擇任務 → 選擇指派員工、指派日期及開始時間 → 儲存指派。或按七天最佳化派工，核對預覽後按確認儲存。尚未指派或日期未到，不代表流程結束。相同未完成任務不重複建立。

- **視窗回報**：找到任務 → 填寫回報 → 選擇結果 → 視需要填情況說明（選填）、選擇照片或手機拍照 → 送出回報。照片最多四張，每張最多 5 MB。
- **直接回報**：找到任務 → 直接按任務右側的結果按鈕。不開啟視窗、不要求失敗原因。
- **聊天回報**：自然語言描述實際結果 → 核對動物、任務與結果草案 → 確認執行；不確認不寫入。照片仍使用工作台；備註可略過。
- **詢問下一步**：只說明條件式後續，不建立回報草案、不寫入、不把假設當成既有紀錄。操作教學才提供完整按鈕步驟。
- 緊急異常先通知主管及獸醫，不等待派工；助理不提供診斷或用藥。

## 一、健康照護（7 條）

| 任務 | 結果／按鈕 | 操作方式 | 系統結果 |
|---|---|---|---|
| 健康狀態待確認 | 健康 | 視窗回報 | 更新健康狀態，結束 |
| 健康狀態待確認 | 生病／受傷 | 視窗回報，可填症狀、受傷部位和照片 | 更新健康狀態、建立問題回報 → 傷病治療 |
| 傷病治療 | 已康復 | 視窗回報 | 更新為健康，結束 |
| 傷病治療 | 尚未康復 | 視窗回報，可填治療及照護注意事項 | → 健康問題追蹤 |
| 健康問題追蹤 | 已康復 | 視窗回報 | 更新為健康，結束 |
| 健康問題追蹤 | 狀況改善但未康復 | 視窗回報，可填改善程度及症狀 | → 健康問題追蹤，最早隔日 |
| 健康問題追蹤 | 狀況未改善／惡化 | 視窗回報，可填惡化情形 | 建立問題回報 → 傷病治療 |

傷病治療在後端歷史任務名稱為「優先確認健康狀況」。

## 二、疫苗（5 條）

| 任務 | 結果／按鈕 | 操作方式 | 系統結果 |
|---|---|---|---|
| 確認疫苗紀錄 | 已施打 | 直接回報，不填日期 | 登錄已施打 → 更新疫苗紀錄 |
| 確認疫苗紀錄 | 未施打 | 直接回報 | → 疫苗施打 |
| 疫苗施打 | 成功 | 直接回報 | 登錄當日施打日期、更新狀態 → 更新疫苗紀錄 |
| 疫苗施打 | 失敗 | 直接回報，不填失敗原因 | 建立問題回報 → 疫苗施打，最早隔日 |
| 更新疫苗紀錄 | 已更新 | 填寫回報 → 已更新 → 實際施打日期（已有可信紀錄可留空）→ 送出回報 | 更新已施打，新紀錄以施打日期加12個月為下次日期 → 下一次疫苗施打 |

沒有可信施打日期時須核對並填實際日期，不可猜測；下次施打日期不用手動填寫，待日期到達再安排及執行。新回報若明確提供實際施打日期，直接回報、回報預覽及聊天草案共用日期驗證：僅疫苗相關三種任務可帶此欄位，且不得晚於今日（REPORT.DOSE_DATE_LABEL／REPORT.DOSE_DATE_FUTURE）。這不改變上述留空、可信歷史日期、既有回報冪等重送及更正政策。

## 三、驅蟲（5 條）

| 任務 | 結果／按鈕 | 操作方式 | 系統結果 |
|---|---|---|---|
| 確認驅蟲紀錄 → 更新驅蟲狀態 | 已驅蟲 → 已更新 | 兩個任務皆直接回報 | 更新為已驅蟲，結束 |
| 確認驅蟲紀錄 | 未驅蟲 | 直接回報 | → 基礎驅蟲 |
| 基礎驅蟲 → 更新驅蟲紀錄 | 成功 → 已更新 | 兩個任務皆直接回報 | 記錄本次入所期間完成日期、更新為已驅蟲，結束 |
| 基礎驅蟲 | 失敗 | 直接回報，不填原因 | 建立問題回報 → 基礎驅蟲，最早隔日 |
| 重新入所 | 原編號重新入所 | 管理者操作（見下） | 取消舊未完成驅蟲任務 → 基礎驅蟲 |

重新入所：管理者登入 → 動物列表 → ＋ 新增動物 → 以舊離所編號重新入所 → 離所動物編號選擇原動物 → 填重新入所日期 → 以原編號重新入所 #動物編號。保留原編號、入離所歷史，恢復在養；不用重建動物或先確認驅蟲紀錄。

## 四、絕育（8 條）

| 任務 | 結果／按鈕 | 操作方式 | 系統結果 |
|---|---|---|---|
| 評估絕育安排 → 更新絕育狀態 | 已絕育 → 已更新 | 兩個任務皆直接回報 | 更新為已絕育，結束，不產生術後追蹤 |
| 評估絕育安排 | 適合絕育 | 專業評估後直接回報 | → 絕育手術 |
| 評估絕育安排 | 暫不適合絕育 | 直接回報，不填原因或日期 | → 評估絕育安排，最早隔日 |
| 絕育手術 → 更新絕育狀態 | 成功 → 已更新 | 兩個任務皆直接回報 | 更新為已絕育 → 術後健康追蹤（判斷來源） |
| 絕育手術 | 未完成 | 直接回報 | → 評估絕育安排 |
| 術後健康追蹤 | 已康復 | 視窗回報 | 更新為健康，結束 |
| 術後健康追蹤 | 尚未康復 | 視窗回報，可填傷口、食慾及活動力 | → 術後健康追蹤，最早隔日 |
| 術後健康追蹤 | 出現異常 | 視窗回報，可填異常及傷口情形、照片 | 建立問題回報 → 傷病治療 |

## 五、現行異常回報規格（原 PR #11，完整研究驗收另計）

醫療更正：原失敗但實際施作，先由管理者核實事實，員工提供原回報至入所範圍內的實際日期與證據（含照片），批准時同一交易補登專屬疫苗／驅蟲紀錄。原成功但確認誤報時，先標記醫療事實有爭議，再於異常回報預覽核對來源、後續任務及作廢影響；批准才作廢且保留稽核。已有待審申請時，獨立醫療作廢／日期更正不得繞過審核。來源衝突、已開始／已完成受影響照護、未核實實際施作或跨入所資料均保守阻擋。舊節及 PR #8 為歷史證據，不是現行操作指引。

員工在本人已完成任務開啟「異常回報」，核對原始及有效版本，選擇更正結果、日期或備註，填原因及證據，提交待審。管理者在資源配置的申請區核對差異、預覽衍生影響、逐項確認後批准或拒絕；原任務仍已完成，待辦取消保留資料列與歷史。已開始或完成的衍生任務及獨立醫療事實須保留。未核實醫療資料不可自動更改。Chatbot 支援本人任務 ID、動物名稱、任務名稱及日期解析、候選選擇、結果及原因補問、明確確認與狀態查詢；舊公開直接收回端點已停用。完整驗收限制見 stages/REPORT_AMENDMENT_REVIEW.md。

2026-12-01 治理候選：舊模型評估頁的全任務重置控制及公開展示重置 API 已退役；既有歷史申請的查閱、拒絕及撤回保留。待辦取消指派與實際未開始的誤標復原不等於收回已完成任務。以下舊逆向章節只供歷史研究，不能作為現行操作指引。

## 歷史五、舊逆向狀態規格（已被異常回報取代，不是操作指引）

前四節正向任務及結果不變；所有回報（含 Chatbot 確認送出的回報）走同一個 weekly report API，依本節規則保存及復原，不按疫苗、驅蟲等類型各自建立收回入口。

### 狀態與衍生任務來源

| 原任務／衍生任務狀態 | 收回後處理 | 操作者 |
|---|---|---|
| 原回報仍在當日，動物在所，無須審核 | 原任務回待辦，通常保留原指派 | 原員工或管理者 |
| 專屬衍生任務未指派 | 從有效任務池取消，原任務與指派資料存入撤回及操作歷史 | 共用復原交易 |
| 專屬衍生任務已指派但仍待辦（含鎖定） | 取消衍生任務及指派，釋放其工時；不影響其他任務 | 共用復原交易 |
| 衍生任務仍有另一有效回報、獨立醫療需求、人工建立等來源 | 保留任務與指派，只解除被收回的來源 | 共用復原交易 |
| 任一衍生任務已開始或完成 | 員工不得自行收回；管理者填原因、確認後才可收回原紀錄。保留實際照護與歷史；相同結果重新回報可沿用已執行衍生任務 | 管理者 |
| 問題已標記解決／回報跨日／舊來源不明 | 顯示審核原因；管理者確認並填原因。跨日原任務恢復待指派 | 管理者 |
| 動物已離所 | 員工不可收回；管理者核對歷史回報後，原任務仍為取消而非重新安排在所照護 | 管理者 |

來源以 `weekly_report_dependencies` 記錄（父回報 → 衍生任務根 ID），同一未完成任務可有多個來源；跨日 carry 任務沿用根 ID。獨立建立的任務、人工建立標記、仍有效的健康異常、疫苗到期或重新入所驅蟲需求，皆須核對後保留。絕育「更新絕育狀態」的術後追蹤依有效手術成功來源判斷，不只看任務 ID 前綴。撤回及已執行衍生關係留在稽核資料，避免重報造成相同工作重複。

### 收回完成回報與誤報更正的差別

- **收回回報／收回完成回報**：取消任務完成登錄，保留真實健康與醫療事實。若保留下來的醫療事實仍需要後續照護，保留該項後續任務。
- **誤報更正**：確定先前回報不符合實際事實，填寫更正原因；以該次回報的前後快照和欄位版本為依據復原，不覆蓋另一個有效回報或管理者後來登錄的資料。若資料已被其他來源使用，保留並提示核對。
- 健康照護：健康狀態、問題回報及照片關聯；疫苗：疫苗狀態、實際施打日期、下次施打日期及年度任務；驅蟲：驅蟲狀態、本次入所的完成日期；絕育：絕育狀態、術後追蹤來源及後續健康問題。
- 真實疫苗／驅蟲紀錄不因收回完成回報而刪除。誤報更正只移除本回報確定新增、未被後續有效紀錄使用、未被其他來源連結的醫療列。已存在的資料不刪除。舊回報若沒有前後快照，或動物已重新入所而入所期間不同，不提供自動醫療復原；管理者必須核對實際紀錄。
- 回報、問題、照片關聯與專屬未執行衍生任務先存入 `weekly_report_withdrawals`，再從有效紀錄移除；不刪除照片實體儲存物件。照護摘要依新的照護事件版本失效，統計重新讀取有效資料。
- 來源與快照表：`weekly_report_effects`、`weekly_report_dependencies`、`weekly_report_owned_tasks`、`weekly_clinical_versions`、`weekly_retained_dependencies`。派工、開始／復原、結案／取消結案、離所及衍生任務取消使用 `weekly_task_operation_history`。既有正式資料不執行全表重設。

### 管理者操作與手機派工

1. 資源配置 → 點選日曆中待辦任務 → 任務詳細資料 → **取消指派** → 確認。原任務保留待辦並返回任務池，釋放員工工時，不必最佳化派工。
2. 誤標執行中：點選任務 → **恢復待辦** → 確認實際尚未開始。已實際執行工作不可用此方式消除歷史。
3. 已解決問題仍需處理：已完成任務 → **取消已解決標記**。只重新開啟問題，不改動動物健康登錄。
4. 代為收回／更正：資源配置 → 選擇原指派日期（跨日可切換歷史日期）→ 已完成任務 → 點選回報 → **代為收回完成回報** 或 **誤報更正** → 填原因；若有後續執行、結案、跨日等情況先核對並確認。不得直接代員工登錄未經確認的正向照護結果。
5. 手機（窄於或等於 680 px）：點選待指派任務池或日曆任務 → 底部固定任務區塊 → 選擇員工、指派日期、可用時段 → **儲存指派**。可按 **取消選取**，既有未執行指派可重新指派或取消指派。日期選項為目前日曆的七日範圍，若需其他日期先切換日曆；時段根據技能、出勤、上下班、休息、剩餘工時及重疊篩選。後端再次驗證，不可早於最早允許日期。
6. 電腦維持原拖曳及任務詳細資料操作；七天最佳化派工先在交易內模擬任務池和排程，回滾模擬變更，僅保存預覽方案。**取消**不改原任務與排程；**確認儲存**才重建並套用方案，資料變更須重新預覽。
7. 動物離所：動物列表 → 離所 → 日期及原因 → 確認；取消所有仍待辦、執行中的在所任務（含逾期與未指派），不再占用工時，保留已完成回報與原派工歷史。

### 新手驗收要求

- 四大流程全部正向結果和共用逆向操作均需使用隔離 SQLite 測試；分別檢查未指派、已指派、共用來源、已開始、已完成、跨日、結案、離所、原始資料與其他有效回報衝突、重報去重。
- 員工只能查看自己回報的可收回狀態；管理者可以核對全所回報。前端以後端回傳的 `withdrawal`（allowed、reason、requires_review、can_correct）為準，不能只看前端日期猜測。
- Chatbot 應先分辨查詢／教學、正向回報草案、已送出回報的收回、未確認草案取消。逆向操作涉及實際醫療紀錄時，指向正確角色頁面與按鈕，不直接寫入；必要時查詢該回報的後端狀態。
- 使用 `python -m unittest discover -s tests -p test_weekly_schedule.py -v`、`python tests/test_care_workflow_dialogue.py`、`python tests/test_chat_workflows.py` 及 `python tests/test_chat_workflow_followups.py`，前端 `npm run build`。CI 成功不代替實際手機觸控操作、既有資料庫遷移備份檢查和真實 Gemini 驗收。本文描述設計與程式實作，不是已通過測試的證明。

## 驗收

上述25條為業務流程分支，拆成28個獨立回報結果，另驗證重新入所及絕育來源分流。操作規格不是測試語料；保留對話在 `backend/care_dialogue_cases.py`，不得用它作為 Gemini few-shot 範例或生成辨識規則。完整 HTTP 回歸：`python tests/test_care_workflow_dialogue.py`。測試使用隔離 SQLite、關閉 Gemini；真實 Gemini 泛化、UI及實際派工須另驗證。

實作來源：`frontend/src/pages/StaffHome.tsx`、`frontend/src/pages/ResourcePage.tsx`、`frontend/src/pages/AnimalCreate.tsx`、`backend/care_workflow.py`、`backend/weekly_schedule.py`、`backend/report_reversal.py`。

### 已執行後續照護的重新登錄

若管理者確認後收回較早的回報，且後續衍生任務仍有已完成的有效回報，重新登錄原本相同結果屬歷史紀錄補登：沿用已完成衍生任務，不再次執行醫療欄位更新、不重複建立醫療紀錄，也保留原已結案標記。若要修改原疫苗施打日期，須先由管理者核對醫療紀錄；新的實際照護應建立新的任務。管理者只在實際看到並確認審核原因後送出審核確認；若確認前後端狀態改變，後端拒絕未經審核的操作。

## V9 安全復原補充（候選，待遠端驗收）

收回完成登錄保留可信、非實際處置的觀察，另記不可變事件；誤報更正才重播剩餘有效事件。涉及實際處置或新增醫療列，兩種模式均禁止一般收回；管理者須核對事實、必要時先以精確來源證據作廢誤報醫療列，再由正式預覽及申請審核交易完成。已執行照護不得重做。來源不明仍阻擋。獨立、同入所期間、尚未開始且不綁施打日期的疫苗確認任務保留。詳見 [V9](stages/UNIFIED_RECOVERY_V9.md)。

照護 CI 增加回報歷史、復原核心及所有 recovery 專用測試，安裝 Hypothesis 執行正式 property tests；不移除原回歸。新 CI 結果待驗收。

## 異常回報更正候選（PR #8，尚未正式上線）

既有第五節是目前正式版本的逆向流程，不代表新規格已完成。新候選使用 `/api/schedule/tasks/{task_id}/amendment-options`、`/amendments` 等獨立 API，員工送出本人回報的更正申請，管理者拒絕或進入影響預覽；預覽不改動任務或醫療紀錄。正式套用目前只支援備註更正，保留原始回報、完成狀態及臨床資料，且需要明確確認、影響版本及冪等鍵。舊收回路徑僅在原回報有新申請或更正版本時阻擋；其餘路徑、結果／日期更正、前端及 Chatbot 尚待整合。詳細限制與 API 見 [異常回報候選](stages/REPORT_AMENDMENT_REVIEW.md)。

遠端回歸 run 46350534149 已成功，獨立 recovery route fixture 已補上新表 migration（a21e79f536ee862ebdac251ebd41d62df2720384）。這是候選範圍的回歸證據，不是完整更正流程或正式部署驗收。

### 異常回報候選：選項與版本（Draft PR #11）

異常回報選項依 `care_workflow.allowed(label)` 取得，標準顯示仍依 `RULES`，額外相容性代碼以 `compatibility_only` 標記。員工提交時需帶入查詢取得的 `base_version_id`（無更正版本時為 null）；舊表單不可默默覆蓋新版本。所有合法結果配對的申請／拒絕測試由規則動態生成。這是待測候選，正式結果／日期更正、全域停用收回、UI 與 Chatbot 尚未完成。


## Amendment UI candidate (Draft PR #11)

Employee completed report cards now open the existing report dialog in amendment mode, with server-supplied options, current result/note, observed version, reason, optional date and evidence reference. Existing photos are displayed, not uploaded through this candidate. Manager resource page lists requests and permits preview/reject and explicit per-task retain confirmation for the supported note-only apply. Direct withdrawal buttons removed from these two pages; legacy API, Chatbot and clinical correction flows remain outstanding. Browser tests replace obsolete direct-withdrawal UI assertions with amendment cancel, approval and stale preview/reject assertions; existing backend legacy tests retained. No result/date approval, full dependency choices or full acceptance claimed. No changes to production deployment settings. Previous source completed 9/11 workflows; document and Graphify document audits failed. New exact SHA CI required.


## Result/clinical-date transaction candidate (PR #11)

Version-bound result application, effective observation overrides, explicit scoped task cancellation/retention and mandatory new target addition/reuse, with clinical-date delegation to the existing audited verified-fact service. Physical outcome changes with unresolved facts remain blocked; no procedure performed or records invented. Task cancellation retains rows and releases placements; old dependency edges archived in report events. Manager UI exposes allowed decisions. Tests add health result cancellation and re-add without reviving cancelled tasks; previous intake nonmutation assertions preserved. Exact source CI pending. Legacy withdrawal and Chatbot retirement still outstanding. No claim of full acceptance.


### 異常回報候選補充（2026-11-30）

必要目標可新增、沿用或在後續可信獨立完成照護已符合必要條件時選擇不新增；不得僅憑目前健康狀態略過。保留中間節點須重新計算下游影響。可信施打日期更正同步調整來源明確的年度任務；隔日重試不可誤用年度任務。完整配對與流程驗收見 stages/REPORT_AMENDMENT_REVIEW.md。

## PR #12 optional notes and consistency triage

The report result, actual date when required, confirmation and amendment reason remain required. Omitted/null/blank report notes normalize to empty; amendment null retains the previous note and blank clears it. Supplementing a pending chat draft requires a new confirmation. Notification read receipts never complete a review. To inspect a user-provided, authorized SQLite snapshot without writes, run `python backend/tools/inspect_consistency_findings.py /path/to/snapshot.sqlite3`. Verify the actual source records before any approved correction; the diagnostic does not perform repair or query production remotely.

## PR #12 rule-derived guide and remaining operational acceptance (2026-12-01)

The four care graphs are generated from backend RULES/GROUPS/next_task, with explicit annual vaccine, sterilization provenance and readmission edges; task color authority is shared with the schedule. A read-only authenticated guide route exposes public workflow and role/confirmation metadata from the registry. Chat suggestions and common prompt examples only populate the composer; explicit send and existing server confirmation remain required. Injury observations support scoped explicit pronoun references and additional injury vocabulary; candidate task selection is limited to today's owned legal tasks. Affected-assignment notifications reuse the existing outbox and shared query in the bell; no new write authority or offline push. Added HTTP rule graph, 24h/30m boundary, rejection and browser prompt-fill regression tests. Exact-head CI pending. No real production SQLite access, paid model invocation, independent manual acceptance or deployment.

## PR #12 exact-head verification and consistency diagnostics

Graphify still builds and audits on CI; the publisher now keeps an intact committed index when the indexed source fingerprint is unchanged. The generated-only commit message no longer requests skip CI. A separate non-source verification manifest can trigger all existing PR workflows on the final tree without a bot-generated moving HEAD. No acceptance criteria are relaxed. Added publication guard regression on evidence-only commit, corrupted graph and modified source. Read-only diagnostic --include-evidence now compares live and cached findings, emits limited source records without notes/photos, and fingerprints the evidence. It never repairs production or makes medical conclusions. Resource pool counts follow the same search and skill predicates as the list; daily totals derive from backend capacity/availability and assigned tasks. Latest source CI pending.

## 治理補充：非核心模型與現行照護分離（PR #13）

舊健康分類、送養、在所量、個體需求／未來需求預測、Stage 2 風險與統計評估已退出正式 HTTP 執行路徑；授權舊用戶端收到 410，保留既有權限。實際動物健康登錄、四大照護流程、資源概況中的資料庫個體參數與預設資源係數、排程與異常回報業務不變。模型不是獸醫診斷，也不再用來產生正式照護資料。離線歷史研究與現行 AI 評估分開。候選 CI 待驗證。

## 治理補充：舊資源估算展示

管理者總覽已移除規則式飼料／基礎照護估算展示，不影響收容容量、可配置工時、待辦及異常；保留現行資料庫資源欄位及相容性回傳，不自行改變庫存查詢、排程、照護或歷史資料。四個無使用的前端套件同步清理，既有回歸及 npm 驗證待 CI。


## 2026-12-01 — PR #14 retired-asset removal

Former offline model adapters, training assets and model-exclusive tests have now been removed from the active candidate tree; historical reproduction is source-pinned at 3fb151977 (see stages/RETIRED_MODEL_HISTORY.md). The current operational requirements, core care rules, task/stock/schedule functionality, historical data, and authorization remain. Retired endpoint 410 rejection contracts remain subject to existing security tests; new cold-start assertion checks absence of retired files. Exact-head CI and independent review pending.


## 2026-12-01 — PR #14 additional retired demo assets

Old standalone demo-reset and estimate-only scripts are absent from candidate tree; the old reset HTTP paths are explicitly fail-closed, not advertised in OpenAPI. Existing stored reset mode compatibility, database, business resource coefficients, reports, care and amendments remain. Current tests assert no writes for all five old reset endpoints. No historical or safety contract is silently certified.


## 2026-12-01 — PR #14 production release scope

Staff generic undo without an outstanding draft no longer suggests retired withdrawal. It directs the staff member to submit an amendment; actual stored completed report and task state remain unchanged. Pending draft cancellation and administrative edit undo are unaffected. Added authenticated HTTP regression. CI pending.


## 2026-12-03 — PR #16 continuation

Candidate API only, existing UI and default workflows retained. For a manager, POST /api/schedule/tasks/{task_id}/placement-preview, /api/schedule/shifts/{staff_id}/{day}/impact-preview, /api/animals/{id}/exit-preview and /api/animals/{id}/readmit-preview return structured impacts and preview_version. The matching existing PATCH/PUT/POST accepts optional expected_preview for stale rejection inside the existing write transaction; original callers remain compatible. Stay simulation reuses original writers under a rollback-only SAVEPOINT. No photo/outbox side effects added. Manager GET /api/schedule/animals/{animal_id}/dependency-graph reads existing observed task/report/stay/version/clinical-origin/schedule evidence; unknown origins omitted/countable, resource conflict not cancellation causation. Filter edge_type. Weekly preview supports opt-in priority_policy=urgent_first and strategy=local; default coverage_first/global unchanged. Local FEASIBLE not global optimal; fallback if quality not certified. Duration quantile helper synthetic offline only. Review findings have stable rule IDs without converting historical warnings to transaction blockers. Incomplete scope and exact CI see matrix.


## PR #16 — scoped report preview and graph navigation

Staff-owned SQL-only `POST /api/schedule/tasks/{task_id}/report-preview` runs the original report writer under a rollback-only SAVEPOINT and exposes field/state/clinical count changes without notes, photos, or other workers' placements. Preview-bound apply accepts `expected_preview`; direct existing report replay stays compatible. Photo-bearing reports must use existing confirmation path; no external storage call in preview. Manager graph endpoint accepts `node_id`, `direction`, `depth` (1–8), and `edge_type` on the already scoped projection; it never authorizes cancellation. Exact-head tests pending.


## PR #16 — observable scheduler evidence

Weekly preview adds per-phase CP-SAT status, exact integer incumbent objective, double-precision bound, acceptance, solver duration and explicit encoding; no optimality claim for a rejected seed replacement or partial phase sequence. Final active pending coverage and prior-placement movement have explicit denominators. `solver_budget_seconds` is optional for paired experiments, shared with local fallback; this is a solver-phase budget and not a hard wall-clock timeout for model construction. Local affected overlaps reuse the typed conflict projection. Actual paired metrics are printed by isolated HTTP tests; larger independent benchmark remains required.


Local scheduling now follows transitive observed interval conflicts to a fixed point, not a single order-dependent pass. An isolated two-animal fixture requires actual local success, exact primary coverage parity with the global comparison, and unchanged unrelated placement; no solver mocks. A local infeasible attempt is explicitly marked before fallback. This does not certify larger workloads or speedup.


## 2026-12-03 — PR #16 natural-language schedule and shelter knowledge

Manager chat preview calls existing CP-SAT and typed constraint authority, not a second scheduler. The result displays pending coverage, placed overdue tasks, unassigned urgent tasks, status and local fallback reason. User must open ResourcePage and explicitly confirm; no implicit attendance update. Chat plans store auth fingerprint/session/version/15-minute expiry and base, deterministic ordinary-population, solve revisions. Apply transaction accepts only matching exact pre-state or expected resource population, then rechecks solve revision and existing placement blockers. The chat scheduler reserves the authenticated session owner in the existing session table before solving, without advancing dialogue version or changing business data. A different login's session clear must not mutate that reservation. Apply and late publication also reject an expired existing chat session. Cancel endpoints only remove scoped chat plan metadata; the owning login's session clear invalidates in-flight publication. Ordinary resource plans remain unchanged. Knowledge responses use current care_workflow and chat_workflows guides, preserve conditional semantics and role boundaries, and abstain on unknown topics. No diagnosis, dosing or patient-specific facts. Exact tests recorded in TEST_EVIDENCE.md; broader acceptance pending.


## 2026-12-03 — PR #16 continuation: transaction, typed plans and paired evaluation

### Current invariant ownership map (verified code references, not a new authority)

| Existing invariant / constraint | Severity | Implementation and affected scope |
|---|---|---|
| Earliest date; eligible skill/attendance/window; rest; non-overlap; daily capacity | hard | weekly_schedule.placement_diagnostics: SCHEDULE.EARLIEST, BREAK, ELIGIBILITY, OVERLAP, DAILY_CAPACITY. placement preview and PATCH reuse it; task/staff/day and neighboring placements. |
| Shift attendance, eligibility, daily capacity impact | review of impacted placement | weekly_schedule.validate_shift_input and shift preview reason codes SCHEDULE.ATTENDANCE, ELIGIBILITY, DAILY_CAPACITY; existing shift writer unchanged. |
| Active animal, legal task type/status/date; task ownership; legal result; report idempotency | hard | weekly_schedule.placement_task and report_in_transaction; chat_drafts.validate_payload/confirm and report_history. Task and current animal, report/derived-task graph, clinical records. Additional stable IDs not yet implemented for all branches. |
| Draft owner/session/auth expiry, snapshot, legal fields/dates, CAS and single commit | hard | chat_agent.admin_action_session, admin_action_preview_state, apply_action; chat_drafts.load/live_status/transition/confirm. Draft, animal, task, clinical data and journal. |
| Stay state and chronological boundary, valid reason, preservation of completed records | hard | main.check_stay_preview, exit_in_transaction, readmit_in_transaction, existing SQL triggers; stay_scope.current/for_report. Animal, old/new stay, active tasks. |
| Actual report/instance provenance, current stay and support groups | hard for impact execution; unknown stays unknown in reads | task_instance_graph.current_edges/current_projection, dependency_policy.evaluate/set_groups, report_amendment and task_journal. Report, original task incarnation, child/support set, journal. |
| Vaccine/deworm status/date conflicts, health/open issue, invalid/future intake or clinical dates | review | consistency_audit.inspect, 12 expanded stable IDs from CARE.VACCINE.DATE_MISSING/STATUS_CONFLICT, CARE.DEWORM.CURRENT_STAY_MISSING/STATUS_CONFLICT/BEFORE_STAY, CARE.HEALTH.OPEN_ISSUE, STAY.DATE_FUTURE/DATE_INVALID and CARE.DATE_FUTURE/DATE_INVALID per clinical table. Dirty triggers on animals, vaccination_records, deworming_events and weekly_issues; refresh per animal, day rollover future-date scope. |
| Schedule coverage/priorities, balance, rest/gap preference and retention | soft objective (not hard feasibility) | weekly_schedule.solve, schedule_quality, local_solve; selected-window pending task and worker/shift scope. Default policy preserved, local feasibility not proof of global optimum. |

This map records current distributed authority, not an assertion of a complete centralized validator. Existing business code and protections remain authoritative. No new policy or clinical recommendation introduced. Reference: source bc2d7751475f62edb3ba8829ab758320945b184f.


## 2026-12-03 — PR #16 API preview and graph scope clarification

- Manager shift, placement, exit/readmission and employee-owned direct report preview routes are additive API contracts; existing workbench UI is not required to submit every new preview. The corresponding writers accept optional expected_preview when supported; legacy callers still use the original transaction guards. A shift preview reports affected assignments and preserves them on shift save; it does not automatically reschedule. Stay/report simulations reuse SQL-only writers with SAVEPOINT rollback. Report preview excludes photo uploads; generated task IDs are provisional. No new medical conclusions or changes to amendment policy.
- The manager-only dependency graph is a read-only current-stay projection with typed scope, assignment, data projection, resource-conflict and evidenced report dependency edges. Cross-animal conflict references are limited to observed shared resource conflicts with verifiable current task scope. Missing provenance remains unknown. The read-only graph projection requires exact current parent, child and root incarnation identities; a mismatched root is omitted and counted as unknown support, not a verified causal edge. Shared edge reads and downstream impact analysis also reject contradictory incarnation evidence. Dependency group writes and evaluations share a fail-closed active-source check, including the existing task-level projection when present; a mixed invalid active source cannot be silently excluded. The explicit legacy report/edge binding contract for NULL task-incarnation stay is preserved, not inferred as a known stay. Bounded upstream/downstream traversal is 1–8 levels and explicitly not a cancellation plan. Existing dependency_policy and amendment/recovery authorities still govern write effects.
- Chat knowledge returns current rule/guide passages and an optional content hash; it is not historical corpus search or a diagnostic tool. Schedule chat prepares metadata only; the manager reviews and explicitly applies through ResourcePage. Apply checks the exact plan/auth/session/version/expiry and existing task/placement state inside the transaction, then checks final placements after simultaneous moves. Independent broader rule and policy coverage remains incomplete.


## 2026-12-03 — Local photo compensation boundary

The existing report and amendment-submission HTTP transactions pass an operation-local upload callback. If an exception escapes the writer while SQLite still owns the active transaction, a successful explicit rollback allows compensation of only local files exclusively created in this operation whose device/inode and regular-file identity still match. Existing committed objects, replaced files, ended/unknown transaction outcomes and all remote objects are not deleted. At this historical increment outer commit failure and process crash were outside the synchronous mechanism; the later photo final-commit section below extends the synchronous boundary, not crash recovery. S3-compatible ownership/version reconciliation remains pending. No external photo write is performed by SQL-only preview.


### 2026-12-03 — bounded local resource expansion candidate

The opt-in local preview first uses the existing affected set and CP-SAT with other movable placements frozen. If the first local candidate cannot certify all movable pending tasks placed on time, or returns 409, it may expand once to at most 32 frozen movable tasks on legally eligible candidate shifts of unresolved tasks (skill, date, capacity and legal windows). Never expand to a full global set in the local attempt; retain real locks and started/completed/historical work. The extra solve is capped at 3 seconds and an explicit budget fraction; model-building time is not a hard latency bound. If still uncertified or expansion is unavailable, use the original global fallback. Local return remains FEASIBLE, never a global optimum; optional diagnostics expose initial_affected_count, expanded_count and per-attempt scope. Default coverage_first/global, revision and confirmed apply remain unchanged. Candidate awaiting exact CI; no independent performance or clinical-policy certification.


### 2026-12-03 — fixed pending earliest validation

The weekly solver rejects current/future fixed pending tasks assigned before their earliest date, matching the existing manual placement hard rule. It does not auto-unlock or repair such an imported inconsistency. Historical/completed/started treatment is unchanged; authorized placement repair and revision checks remain in the existing writer. Development regression pending exact CI.


### 2026-12-03 — Photo transaction final commit candidate

Photo-bearing report and amendment submission routes opt in to final SQLite commit within the existing new-local-photo compensation context. A synchronous commit failure with an active transaction can now roll back and remove only exclusively created, still identity-matching operation files. A completed/unknown commit preserves files. Non-photo routes retain the existing connection commit behavior. S3 deletion, process crash recovery and remote ownership/version reconciliation are not addressed by this increment. No external object operations in tests. Exact CI pending.


### 2026-12-03 — Verified event conditions in chat preview

Explicit event-asserted chat requests use the same weekly preview snapshot and match leave, shift update and newly created urgent task event records after the selected `weekly_applied.event_id`. They require an applied baseline and every requested event family; ordinary preview behavior remains unchanged. At this historical increment event rows lacked an affected shift date. The later nullable shift_day and explicit shift-date sections below extend date evidence; unqualified event counts still establish only post-baseline presence, not date-specific causation. All existing hard constraints, other event inputs and manual confirmation/revision remain enforced. Exact CI pending.

The server stores the event watermark in the event-asserted plan and rechecks it at publication/apply. A metadata-only baseline advance invalidates it; ordinary preview/apply contracts remain unchanged.


### 2026-12-03 — Dependency evidence coverage candidate

Current-stay graph counts incomplete active support bindings as unknown rather than silently dropping them during projection. Known prior-stay dependencies remain excluded. A resource conflict must have an incarnation matching the actual scheduled task animal and current stay; unresolved conflict evidence is counted without exposing a fabricated node. Read-only, manager-scoped; not a cancellation verdict. Exact CI pending.


### 2026-12-03 — Offline duration evidence inventory candidate

`python backend/tools/inspect_duration_evidence.py <authorized-disposable-snapshot>` opens SQLite read-only, inventories task incarnation, stay, lifecycle state/assignment and report binding evidence, and reports aggregate classes by allowlisted task type. No IDs, notes, time intervals, migrations or solver changes. A start/completion observation does not verify continuous labor, pauses or waiting; eligible real labor samples remain zero until an approved measurement source exists. Exact CI pending.


### 2026-12-03 — Earliest start boundary candidate

The existing earliest scheduling predicate is reused by placement, global/local solve and the delayed-report check. Starting a current assigned pending task before earliest now fails before state/audit changes; an old delayed position remains movable and an imported inconsistent lock requires authorized repair. Existing direct historical report rules and reset-start behavior are unchanged. Exact CI pending.


## 2026-12-03 — runtime knowledge and shift date evidence

- Daily shift writes persist the actual route date in nullable weekly_events.shift_day inside the same transaction; the additive migration leaves historical rows unknown. Required event presence retains the original selected applied event watermark semantics. Authorized chat preview additionally reports in-window/outside-window/unknown date counts for requested leave/shift events. These counts are diagnostic, not an event filter, a claim about historical dates, or permission to apply automatically.
- Found knowledge receipts retain the existing passage hash and add source_file_sha256 for the two allowlisted current runtime guide files actually cited. The value hashes observed source-file bytes, not a Git commit or proof of independent SOP approval; missing/packaged source remains null. Denied and unknown results expose no source file hashes. No external SOP, arbitrary path read or historical retrieval is authorized.


### 2026-12-03 — Explicit shift-date event assertions (development candidate)

Example: `依照上次套用後已登錄的請假與班表更新 班表日期：明天 重新排程 今天 全域`. The explicitly requested shift day is distinct from the rolling seven-day start. Every requested leave/shift kind needs a matching recorded shift_day after the selected applied event watermark; unknown legacy dates and other days cannot satisfy it. Relative or ISO dates within the selected window are accepted. Mixed urgent-task/date assertions and unsupported modifiers are rejected. Exact-date counts are separate from the original event counts; local/global solve still considers all current constraints. This is a preview assertion, not a statement about current attendance or a dated solver filter. Publication rechecks the captured revision (or exact resource population revision); existing apply/session/baseline confirmation remains mandatory. No automatic scheduling write, new migration or inference of historical dates. Exact development CI passed at 1c4413d; wider independent coverage remains pending.


## 2026-12-03 — Source-bound care content review at 59c82f3

Current report graph requires matching task instance and stay, task state done and verified_submission; contradictory active report/pending task increments unknown report_scope. Matching immutable clinical origin is required even when a replaced row has identical values; verified fact and attestation are distinct. The current graph is read-only, not a cancellation plan. Four seeded HTTP report/reassignment races observed both allowed orderings (two report 200/move 409, two report 403/move 200), four last-event SQL rollback successes, one eventual report per case and unchanged idempotent replay; no unsafe double commit. [Exact Care job](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47088446617/job/144190692609) ran 110 weekly tests in 53.176 s, 308 aggregate executions. This is bounded development evidence, not a proof of all concurrent operations. The explicit shift-date assertion passed at 1c4413d; no clinical priority or duration policy is newly approved.

Photo storage authority: [care_photos.save/new_local_photo_writes](https://github.com/Yeargao/shelter_complete_ready/blob/59c82f3f9d9f05f47f21f2c746968fe89cdff73d/backend/care_photos.py#L51) and [report/amendment route callers](https://github.com/Yeargao/shelter_complete_ready/blob/59c82f3f9d9f05f47f21f2c746968fe89cdff73d/backend/recovery_routes.py#L58). Local rollback compensation is limited to exclusively created identity-matching regular files and a confirmed rollback; the photo-bearing final commit now occurs inside that boundary. Remote put returns are not persisted as ownership/version records; synthetic lost acknowledgement and SQL failure tests preserve unresolved remote objects. No remote deletion, provider inventory, production store, or crash reconciliation is certified. [Offline duration inventory](https://github.com/Yeargao/shelter_complete_ready/blob/59c82f3f9d9f05f47f21f2c746968fe89cdff73d/backend/tools/inspect_duration_evidence.py#L109) is read-only; solver_input_authorized false and eligible_real_labor_samples 0; observed lifecycle timestamps are not active labor. Add these two actual dependency paths to the care authority map; photo writes also belong to amendment. Review and external evidence remain open.


## T13 conditional guidance normalization repair

A literal HTTP development oracle found that the canonical public outcome 狀況未改善／惡化 was not found when the existing request normalizer converted the slash to ASCII. Exact conditional knowledge matching now uses the same NFKC normalizer for input and canonical labels, preserving original passage, source, and all transition rules. Guidance remains hypothetical and read-only. New exact CI pending.


## 2026-12-03 — P17 resource changes and task-execution boundary

The manager-only /api/schedule/resource-impact projection reads current existing weekly_tasks and effective staff/daily shifts in a query-only transaction. Scope is today through seven rolling days plus existing future assigned pending/in_progress days; history excluded, and candidates are individual on-time pending pool checks within the stated candidate dates. Reuse daily_limit/windows/eligible, overlap and earliest authority; quarter-hour effective capacity subtracts existing scheduled_hours; completed work occupies capacity but is not a movable conflict item. Display capacity shortages as resource-level deficits (related tasks are not individually required removals); fixed/started work is not automatically moved, deleted or unlocked. Unknown staff/capacity is not zero. Candidate qualification, capacity and contiguous free time do not certify simultaneous solver feasibility. Projection does not populate or invoke CP-SAT. New staff/global staff previews and existing extended shift preview bind existing revision + proposed input; legacy assignment_snapshot hard rejection remains unchanged. Confirmed staff edits use the original weekly_staff_change trigger, creation records one staff_change in the insert transaction; exact identical edit is a no-op. Save does not change existing assignments. Direct manager start now checks existing placement_diagnostics before audit/writing state, in addition to existing earliest/date/state/ownership authority. Direct care reporting/history and amendments are not redefined as execution permission; factual-report policy remains separate. Existing revision digest is conservative and still hashes existing tables; no independent scalable benchmark or new clinical policy is asserted.

Exact 8d5886d1e8c598a4dc9c4f4659648f3f44b7ad73: care run 47141938109/backend job 144379518981 passed 113/113 weekly tests in 52.285s; new real HTTP tests verify future skill scope, current/full vs scoped projection agreement, read-only dumps, stale/duplicate create rejection, single staff event, rejected start/manual placement, zero solver invocation, leave capacity 5→0 quarters with 3 occupied including one completed, and new-staff candidates without assignment. See TEST_EVIDENCE.md for exact limitations; full P17 addendum validation remains pending.


P17 D-03 follow-up: if existing occupied intervals are incomplete or out of range, the candidate projection conservatively returns `unknown_time_days` rather than treating the interval as free, even when remaining quarters suffice. No change to scheduling or placement writer policy. New independent HTTP development cases are pending exact CI.

## 2026-12-04：排程介面操作變更（待 CI 驗證）

員工資料及請假採置中彈出視窗；儲存仍遵循原確認流程。重新排程採全域預覽、檢查任務變動、確認儲存。局部排程暫停，舊更正申請及未解決資源衝突的前端入口移除；既有歷史紀錄、照護更正新流程和後端安全檢查不刪除。

## 本地離線領養分析候選

現行隔離展示模式的 API 由 SQLite 衍生表讀取領養等待指數及 SHAP。既有照護條件與推薦資格獨立核對，無分數的動物可在分析瀏覽顯示，未列入有分數的推薦順位。圖表使用 raw margin，顯示用的 0–4 指數為獨立欄位。外觀搜尋由既有 CLIP 與索引處理。現行候選前端移除登入後自動派工，資源配置保留手動預覽和確認。原生運算沿用 PriorityGate 與既有 Worker，SQLite 側車租約可恢復派工純計算，私人照片及文字工作需要原請求重新接續。資料、指令和驗證範圍見 [LOCAL_RUNBOOK.md](LOCAL_RUNBOOK.md)。

## 領養研究隔離（待驗收）
領養 API 只允許管理者，現階段因原論文映射未確認而拒絕推薦（503）。不修改動物、入離所、照護、派工或資料庫；原四大照護規則及資料保持。資料稽核與研究阻礙見 [research/adoption/README.md](research/adoption/README.md)。

CI environment repair: constrain OpenTelemetry API to the last known passing version (1.45.3) through backend/constraints.txt. FastAPI 0.165.1 with newly resolved 1.46.0 raised get_logger TypeError in both new and existing HTTP tests. No care business logic or criteria changed; new results pending.

Adoption data preparation is offline/read-only; the shared 14-factor scoring module preserves missingness and emits coverage denominators. The 80-dog dry-run manifest does not create shelter records. Existing clinical and scheduling rules unchanged.

The candidate offline demo importer creates a new explicitly named SQLite DB with 80 source-traceable dogs and unknown clinical fields; original DB remains intact. Existing init and care rules, not invented medical events, must generate tasks. Clinical initialization and import rollback acceptance pending.


## 隔離犬隻重複建檔研究介面（BIFOR v1.1）

`GET /api/animals/bifor/status`、`POST /api/animals/bifor/check-preview` 及 `POST /api/animals/bifor/confirm` 僅管理者可用。預設停用；必須使用另行授權的 `bifor-demo-*.sqlite3`、`SHELTER_DB_PATH` 指向該檔、`SHELTER_BIFOR_ENABLED=1` 與 `SHELTER_BIFOR_ISOLATED_ACK=1`。權重及私有 gallery JSON 各有獨立 SHA256 固定值（`SHELTER_BIFOR_CHECKPOINT[_SHA256]`、`SHELTER_BIFOR_GALLERY[_SHA256]`）。索引契約見 `backend/bifor_gallery.py`。每張照片需人工核對個體及授權；不自動下載、不推定真實照片授權或模型正確性。使用現有入所 writer；確認與歷史入所同一 SQLite 交易。一般新增犬隻 API 在隔離啟用模式拒絕繞過檢查；正常環境保持原行為。已存在且離所的候選沿用原 ID；已在所者應停止並開啟既有資料。新增犬隻後，私有 immutable gallery 必須重新建置，否則拒絕繼續檢查。候選 snapshot、分數、query SHA 及人工授權聲明記錄在隔離 DB；照片顯示、實際照片保存／重新索引、正式環境保護及 UI 尚未完成。不可對正式資料庫啟用本研究 API。測試為隔離 fixture，不是研究或正式驗收。


### 隔離 BIFOR 前端候選介面

新增動物的犬隻送出前查詢伺服器 BIFOR 狀態；正常停用時沿用原新增流程，隔離模式必要但未設定時拒絕儲存。啟用時保留表單內容，進入 1–3 張單犬照片與來源授權確認、候選 ID/分數/既有資料連結、人工確認依據；已在所候選只能返回既有資料，已離所候選可沿用原編號重新入所，不確定返回且不寫入。確認結果不明時只能重試相同確認。候選精確比對照片尚未提供，額外照片尚不會保存或更新 gallery。正常編輯、非犬隻與其他照護流程未改動。七種寬度的實際 app 瀏覽器 fixture 測試不等於官方模型驗收。


### 現有展示資料的領養速度模式

獨立隔離 `adoption-showcase-demo-*.sqlite3`，需要 `SHELTER_DB_PATH` 精確指向此副本、`ADOPTION_EXPERIMENTAL_ENABLED=1`、`ADOPTION_SHOWCASE_ENABLED=1`、`ADOPTION_SHOWCASE_ISOLATED_ACK=1`。沿用既有管理者問卷與篩選規則，使用既有固定 SHA 的 native XGBoost ZIP。現行領養資格與品種映射需獨立核對，`ADOPTION_SHOWCASE_REVIEW` 和 `ADOPTION_SHOWCASE_REVIEW_SHA256` 同時配置；review 包含 animal_id、當前欄位 fingerprint、breed_code/source、adoption_eligible、reviewed_by、eligibility_source。沒有核對或欄位變更、缺年齡、未知照護時待確認；其他物種 N/A，先篩選後真實推論。未核對時可開啟問卷但沒有假推薦。歷史資料模式不變，不得用隔離模式當正式領養資格。


## BIFOR source-based 80-dog showcase (development checkpoint)

Owner-authorized independent showcase replaces the previous proposal to infer current 80-row provenance from Austin data; the original 162 records and history remain protected. `backend/bifor_dataset.py` audits the official archives without extracting or modifying them. Sibetan identity comes from the full `gt_sibetan.json`, not tracklet folder numbers; YT-BB-Dog uses upstream target folders. Seed 162 orders selection, with two or three distinct RGB crops per identity and different tracklets preferred. Source identity, member name, photo SHA256, archive SHA256, ground-truth SHA256, CC BY 4.0, official source and DOI are retained. The selected identities are source-namespace labels, not independently verified cross-dataset biological identity. A partial audit is explicitly incomplete and must not be imported as a complete 80-dog roster. No image bytes or original clinical records are published by this script. The existing model, intake transaction, care scheduler and production database are unchanged.

Run locally with both verified official archives and explicit root directories (adjust YT root to its actual layout):

```bash
python backend/bifor_dataset.py --sibetan Sibetan.zip --yt YT-BB-Dog.zip --out dog-source-manifest.json
python -m unittest discover -s tests -p 'test_bifor_dataset.py' -v
```

An explicitly partial source audit may use `--partial-audit` with only Sibetan. Full clinical synthetic generation, dual-model DB integration, exact candidate image persistence, real-weight verification and deployment remain separate pending work. Official data source: https://www.lirmm.fr/YT-BB-Dog_Sibetan/; paper DOI: https://doi.org/10.1016/j.ecoinf.2025.103547. Model weight and third-party material rights require separate release verification.


### 2026-12-05 — BIFOR original-source showcase continuation
- Seed 162; reference date explicitly supplied; all source photos/identities are original dataset labels, while breed (synthetic Mixed Breed, PetFinder code 307), age, sex, health, vaccination, deworming, sterilization, intake, feed and care estimates are simulated. No real clinical approval. The seed builder refuses incomplete 80 identities or existing databases; original image bytes reside once in SQLite. Native XGBoost is validated for all 80 before publication of the local isolated DB. A separate synthetic opt-in is required for current-row adoption filtering and ranking; existing reviewed and historical modes are unchanged. `SHELTER_BIFOR_SYNTHETIC_ACK=1` is not a production approval. No vector index or exact candidate display is claimed yet.
- Official archives acquisition is a bounded CI attempt; only audit metadata is uploaded, not images, database, or model weights. Cross-dataset biological identity and public deployment rights remain unverified. Local uploaded f(2) smoke: 59 identities × one photo, strict checkpoint load, finite unit 768-d vectors, 9.28 s CPU inference; checkpoint SHA-256 cceb7c464ab6fe7346a8627fabf3452fce1d3815a7d95f17fcb279036452b08c. Not an accuracy or full-gallery result.

Offline: `python backend/bifor_showcase_seed.py --sibetan Sibetan.zip --yt YT-BB-Dog.zip --db bifor-demo-showcase-local.sqlite3 --reference 2026-12-05` (use actual archive roots). Care data and original photo attribution are separate; use current animal rows, not copied model features. Existing staff approval is not bypassed outside the dedicated synthetic scope.

### 2026-12-05 — SQLite-backed gallery candidate
- Initial offline index uses the pinned existing BIFOR checkpoint and 768-d preprocessing; run `python backend/bifor_showcase_index.py --db bifor-demo-showcase-local.sqlite3 --checkpoint bifor.pth --sha256 cceb7c464ab6fe7346a8627fabf3452fce1d3815a7d95f17fcb279036452b08c` with the app stopped and SHELTER_DB_PATH unset. Do not run on the original database. In the explicitly acknowledged synthetic scope, current gallery rows, photos and vectors are validated against digests and model version; the existing intake confirmation CAS and BEGIN IMMEDIATE transaction now persist accepted crops/vectors and maintain the same dog identity on readmission. Candidate image thumbnails are derived from the exact matched photo, with original SHA and provenance. Exact duplicate photos cannot be assigned to a different dog. Existing immutable gallery mode and original database are unchanged. Staff-added dogs are not automatically assigned a synthetic breed/eligibility review. Dynamic-gallery unit tests use fixture vectors; no actual full-gallery E2E or deployment claim.
- Previous seed source commit 05a5a1ea824055558a37a6f664cf4ec2c65d0590 passed BIFOR run 47529696390 (35 BIFOR + 4 coverage + 4 snapshot + 7 adoption showcase tests, 50 total, fixture browser success). Official source acquisition run 47529696448 downloaded both 11.67 MiB and 582.8 MiB archives; failed on unique 2723-target directory-root assertion. Diagnostic-only commit b7f4225fcc80e02d09788b2fc7d08e6180c17b98 prints layout and excludes __MACOSX roots without weakening count. Real source acquisition and new dynamic integration pending verification.

### 2026-12-05 — Official archive packaging confirmed
- Acquisition run 47530289512, job 145705705949: outer YT-BB-dog archive contains `YT-BB-dog/YT-BB-Dog.zip` (552204648 bytes) and `YT-BB-dog/YT-BB-Dog_random_bckg.zip` (64208554 bytes). Only the original nested archive is eligible; the background-augmented test copy is excluded. Still require exactly 2723 upstream target folders, 59 Sibetan source identities and 80 unique selected labels. CC BY 4.0 attribution includes the BIFOR paper and YouTube-BoundingBoxes paper; source-only generated DB artifact contains no weights or original shelter records. Official weight download and strict previously pinned SHA-256 comparison are separate functional verification; all-photo embeddings and one held-out-crop Top-5 query per source label are functional coverage, not real-world model accuracy. No public production activation.
- Dynamic intake can explicitly confirm an already active dog without creating a new stay, preserving identity and care state, while appending verified photos in the existing transaction. Exited candidates still use the existing readmission rule. Candidate review displays submitted photos and matched crop previews. Gallery scans stream photo bytes instead of collecting all BLOBs. No actual latest-CI or deployment success claimed before evidence.

### 2026-12-05 — Verified original YT split layout
- Run 47530610167/job 145706714776 confirmed actual inner image layout `YT-BB-Dog/train/<identity>/<image>` (2000 folders), `YT-BB-Dog/test/<identity>/<image>` (723 folders). The previous single-root assertion failed; update source parser to preserve original split in provenance and reject duplicate raw identity labels across splits. Audit all 2723 and prefer held-out test labels for the remaining 21. Not a proof of independent research validation. The augmented dataset is excluded. Current all-80 source and native CI remain pending until this exact code runs.

### 2026-12-05 22:35 Asia/Taipei — official native source success; app acceptance continuation
- Exact source d4696df077ff53a92ec7e008f92d1ff7809126d9, acquisition 47530786598/job 145707283126: both official archives verified, 59 Sibetan + 21 YT test labels, 240 source photos, actual native XGBoost 80/80, official f(2) checkpoint SHA-256 cceb7c464ab6fe7346a8627fabf3452fce1d3815a7d95f17fcb279036452b08c, actual BIFOR 240 embeddings / 80 dogs / 80 Top-5 functional queries, gallery digest aa0f0a7bce76909b410d5d3d0e290ccede859d92b7845d329829b8b2cc2d682a. Source archive audit: Sibetan 1753 unique photos (2 same-identity duplicates deduplicated), YT 27036 unique photos, no invalid crops. Artifact 15937136912 is the unindexed DB; artifact 15937157080 native coverage. No model accuracy claim. Source Graphify metadata d4696df0 vs generated HEAD ab179f4f48750d3c3b3dd98977588cfb2fd70555: 258 generated-only paths, no code delta. Consulted frontend-backend-api and transaction-safety indexes, actual main, intake, index, adoption, browser and scheduling routes; retrieval timing and tokens unknown. No paid API.
- New native app acceptance uses a disposable copy of the real 80-dog indexed seed, actual FastAPI + Vite + actual model weights, seven widths for both interfaces, 16 questionnaire combinations, real RBAC, exact-photo duplicate refusal, active existing identity idempotency, two concurrent stale checks, care report and resource totals. Preserve baseline seed and original tracked DB bytes. Upload indexed database as separate short-lived CC BY attributed artifact; no checkpoint bytes or mutation of source seed. Startup must not copy original roster into missing independent showcase path. Native app CI pending; deployment license and independent cross-dataset identity review remain separate blockers.

### 2026-12-05 — Native browser failure and repair
- Exact source f13ff3123d3d677cc7d26526e201c8c19b537d62, run 47531722743 job 145710190444: real data, XGBoost, official f(2) digest and 240-vector/80-query native stages passed; indexed DB artifact 15937567877 (3961405 bytes). Browser test failed 7 subtests at Playwright get_by_alt_text partial matching `候選比對照片 1` also matched image IDs 139 and 110 (strict mode violation). API portions after subtests completed, but overall job FAILED; no seven-width pass. Fix exact locator and assert a unique visible image with exact returned src, retain all widths, gate success print on full width coverage. Trigger native workflow on test changes. New exact-head CI pending. Prior contract run 47531722731 job 145710190371 passed 39+4+4+7=54 tests; fixture browser 145710190034 passed. No paid calls.
- Read-only provider inspection: Render production shelter-backend is free, autoDeploy main, build `pip install -r backend/requirements.txt`; last live commit 873d8343da474c24ca4aee100425b1e5b371520c. Staging is a separate older branch, free and manual deploy. Vercel shelter-complete-ready production READY at same main SHA. No deployment changes. Render Free local SQLite/uploads are lost on restart, redeploy or idle spin-down (https://render.com/docs/free); persistent disk requires paid service. Current service cannot satisfy persistent-write requirements with local SQLite; no paid resource changes authorized. Upstream BIFOR GitHub metadata MIT code license; official dataset website states `All the datasets cited here are licensed under the Creative Commons Attribution 4.0 International license.` The separately downloaded weights are not expressly covered by that sentence. Kaggle competition terms allow academic and other noncommercial use of competition data; live deployment rights still not positively established. Preserve release gate.

### 2026-12-05 22:49 Asia/Taipei — native app acceptance passed
- Exact functional/test source f0ba8f58ac767d09028056992a25a5774903494d, GitHub Actions native source run 47532224685/job 145711749591 COMPLETED SUCCESS. Actual 80 source-labelled dogs, 240 photos/embeddings, native XGBoost 80/80 and BIFOR 80 held-out-photo Top-5 queries, gallery digest aa0f0a7bce76909b410d5d3d0e290ccede859d92b7845d329829b8b2cc2d682a. Native browser log: `Native browser width passed: 320`, 360, 390, 768, 1024, 1280, 1440; `Native app acceptance: 7 viewports, 16 questionnaire combinations, concurrent CAS, RBAC, care and resource integration`; `Ran 1 test in 21.994s` / `OK`; source seed SHA check OK. Actual app on disposable copy, not model accuracy, not production deployment. Indexed DB artifact 15938141477 (3961405 bytes), source-only artifact 15937163661. Original tracked DBs/model untouched. Contract and ordinary PR checks largely passed; confirm remaining exact-source workflows individually before release. Graphify generated head 5e99ab8b19d6a175b806ac98aeb780d17427ac0f requires source equivalence verification. New docs-only receipt does not create new functional proof.
- Local CPU resource probe using actual uploaded f(2) checkpoint (pre-extracted separately), exact ConvNeXt-small adapter architecture and 3 original crops, strict SHA and tensor load, plus XGBoost native model and one valid synthetic input: process peak RSS 697.9 MiB, BIFOR batch of 3 took 0.752 s, finite 768-d vectors and XGBoost prediction. This excludes full FastAPI, scheduling, concurrency overhead and is not Render measurement. Render Free and Starter both 512 MB, below observed probe peak (https://render.com/docs/compute-plans); durable SQLite needs a persistent disk or separate durable datastore. Standard 2 GB is a candidate to benchmark, not certified capacity; no paid changes. Upstream MIT notice retained in THIRD_PARTY_NOTICES.md; inspected uploaded inner f(2) archive contains bifor.pth only, no license. Dataset rights confirmed separately; external checkpoint/public model operation rights remain open. No merge or deployment, no change to original live service.

### Run the accepted isolated academic demo locally

Download the indexed database artifact from https://github.com/Yeargao/shelter_complete_ready/actions/runs/47532224685/artifacts/15938141477 (short-lived). Extract it to a new private working folder; keep the original seed and work on a copy whose name starts with bifor-demo-showcase-. Obtain the official f(2) checkpoint from its source independently; do not publish weight bytes. Use PowerShell in repository root (adjust paths to your local files; do not point to backend/showcase.sqlite3 or production). Local-only demo passwords are not production credentials.

```powershell
python -m pip install -r backend/requirements.txt -r backend/requirements-adoption-speed.txt
python -m pip install torch==2.10.0 torchvision==0.25.0 --index-url https://download.pytorch.org/whl/cpu
npm --prefix frontend ci
$env:SHELTER_DB_PATH = (Resolve-Path ".\bifor-demo-showcase-source.sqlite3").Path
$env:SHELTER_BIFOR_CHECKPOINT = (Resolve-Path ".\bifor.pth").Path
$env:SHELTER_BIFOR_CHECKPOINT_SHA256 = "cceb7c464ab6fe7346a8627fabf3452fce1d3815a7d95f17fcb279036452b08c"
$env:SHELTER_BIFOR_ENABLED = "1"
$env:SHELTER_BIFOR_ISOLATED_ACK = "1"
$env:SHELTER_BIFOR_SYNTHETIC_ACK = "1"
$env:ADOPTION_EXPERIMENTAL_ENABLED = "1"
$env:ADOPTION_SHOWCASE_ENABLED = "1"
$env:ADOPTION_SHOWCASE_ISOLATED_ACK = "1"
$env:LLM_ENABLED = "0"
$env:OMP_NUM_THREADS = "4"
python -m uvicorn main:app --app-dir backend --host 127.0.0.1 --port 8001
```

In another terminal run `npm --prefix frontend run dev`. Open http://127.0.0.1:8000 locally. The default manager account in the isolated demo uses password 01; do not expose this test configuration to the network. No production settings or provider changes are implied. Use SQLite backup before modifying a valuable demo DB; the original 162-row database remains separate.

### 2026-12-05 23:10 Asia/Taipei — owner-approved low-memory continuation
- Owner explicitly waives persistent-storage requirement for the temporary showcase only; continue no-cost capacity solution using Dynamic Batch Size + Admission Control + Model Eviction. No authorization to erase or replace original DB, publish externally hosted weights, change paid plan or bypass public model license/CI gates. Prior exact functional source f0ba8f58 and latest docs head 4fb95656: respectively 16/16 and 14/14 workflows success. Graphify source f0ba8f58 matches current code via generated/docs-only compare; consulted frontend-backend-api and transaction-safety, read actual main, BIFOR and adoption inference/routing/index, workflow and constraints. Retrieval tokens/time unknown. Existing full PyTorch probe peak 697.9 MiB model-only exceeds 512 MiB; batching alone cannot shrink simultaneous native frameworks.
- New opt-in isolated Linux runtime: original f(2) weights exported offline to bounded sequential FP32 ONNX segments (no retraining, no quantization, pinned manifest and per-segment SHA, same preprocessing/spec). Process-level working-set accounting uses cgroup memory.current minus inactive_file, bounded queue before request parsing, one active API request, adaptive batches, one segment resident, child worker exit/kill and wait for complete native allocator eviction, XGBoost model-only metadata in web process and native prediction in mutually exclusive child. Refuse insufficient budget/oversize/timeout; no fallback or unconfirmed DB write. Original default/legacy modes preserved. Low-memory BIFOR cap 5 MiB body and 4 megapixels per crop; single ASGI worker. CI new hard 512 MiB no-swap Docker acceptance with real indexed artifact from run 47532224685, all 80 original FP32 parity probes, full previous seven-width native app test and cgroup OOM evidence. Exported model weights remain ephemeral CI files; no upload. New exact-source tests pending; actual Render CPU quota and production licensing not certified. No paid API or plan change.

### 2026-12-05 — constrained export fidelity verified, CI repair
- Run 47535464064 job 145721767578 at fabfd2f9: exact checkpoint export 9 FP32 segments, max 24050925 bytes, manifest c2d35d3e4f14e4e822356297b35fab1c9f5db2c1d453c945b6661c18206e4c36. Actual 80 identity parity `max_abs=2.63667566e-07, min_cosine=0.999999999999, identical_top5=80`. Three policy tests pass; two admission tests failed because offline parity environment lacked Starlette. Keep all tests, replace rejection helper with native ASGI JSON response (no dependency), preserve RBAC before admission and add bounded chunk/timeout handling, safe worker error category and observable eviction logs. Also compare original vs batched XGBoost all 80, actual 350 MiB controlled pressure refusal/recovery, 0.1 CPU quota alternating three-photo and 80-profile inference. No hard-cap proof from failed first run. Graphify generated-only head f422bb9 confirmed. Re-run exact-source CI.

### 2026-12-05 23:31 Asia/Taipei — 512 MiB dual-model capacity gate passed
- Exact functional/test source 6a1f9de72106fea4d7a6529961d9df10098edf73: all 17 triggered workflows SUCCESS. Native contract run 47535990482 job 145723411146: 45+4+4+7=60 tests OK; fixture browser job 145723410881 passed. Constrained run 47535990602/job 145723411568 SUCCESS: pinned original f(2) -> 9 FP32 ONNX segments, largest 24050925 bytes (22.94 MiB), deterministic manifest SHA256 c2d35d3e4f14e4e822356297b35fab1c9f5db2c1d453c945b6661c18206e4c36. 80 actual identity probes vs original gallery: max_abs 2.63667566e-07, min_cosine 0.999999999999, identical Top5 80/80. XGBoost 80 profiles max_abs 0.0, batches 32/32/16. Whole actual app at hard cgroup 536870912 bytes, swap max 0, 1 CPU: all seven viewport tests and 16 questionnaire combinations, real care update, concurrent CAS/idempotency, RBAC, candidate previews and source/DB integrity passed. Pressure injection to about 350 MiB: BIFOR/adoption/BIFOR 503 with Retry-After 5 in 0.001s each; no animal/stay/clinical/photo/vector mutation. After release docker update cpus=0.1: BIFOR three original crops 200/25.480s, adoption 80 recommendations 200/12.300s, BIFOR three crops 200/25.506s. Sampled container working-set peaks 183.6/171.8/186.0 MiB; all-test cgroup memory.peak 381698048 bytes (364.016 MiB, includes ballast and file cache); memory.events max 0, oom 0, oom_kill 0, Docker OOMKilled false, no native worker remaining. Original source seed sha check OK, tracked DB/model unchanged. Artifact 15939547216 retains sanitized backend/frontend/cgroup/CPU/pressure evidence only (7 days). Graphify generated head 4c168ecdcb03cd115f8e563a9b694de0c4d4462f compare to tested source 266 graph-only paths, no functional changes. No paid calls, no retraining, no checkpoint or derived ONNX binaries uploaded. This is actual Docker constrained acceptance for dual-model flows, not a real Render deployment, all-feature solver benchmark, or empirical model accuracy claim. Batch shrink policy unit-tested; actual moderate-pressure shrink latency not separately measured.
- Owner waives persistence for temporary isolated demo; no persistence blocker in that scope. Docker RAM capacity gate is resolved for tested workflows. Public external BIFOR checkpoint and XGBoost operational deployment rights and live provider configuration/runtime verification remain unresolved; do not merge main or deploy until original release conditions are satisfied. 0.1 CPU latency is an explicit performance tradeoff; no paid tier upgrade. One ASGI worker is required, 5 MiB BIFOR JSON and 4 MP crop limits are intentional bounded-resource restrictions; do not silently relax or claim multiple-worker support.

### Run the constrained dual-model showcase (Linux / Docker)

The capacity-accepted source is `6a1f9de72106fea4d7a6529961d9df10098edf73`. See the [512 MiB workflow](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47535990602) and [evidence artifact](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47535990602/artifacts/15939547216).

1. Obtain the authorized official original BIFOR f(2) checkpoint independently. Offline export on a machine with enough RAM; never install/load PyTorch in the constrained web process. Use the exact checkpoint hash. Export directory must not already exist.
2. Download the accepted indexed seed from run 47532224685, keep it separate from the original shelter database and use a disposable copy. CI artifacts expire after seven days; rerun the official source acquisition workflow to regenerate the attributed seed, verify its gallery digest, and update the pinned acquisition run for the constrained workflow before re-testing.
3. Example (Bash on Linux, repository root; set up the export dependencies in a separate virtual environment):
```bash
python -m pip install torch==2.10.0 torchvision==0.25.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install onnx==1.20.1 'Pillow>=10,<14'
CHECKPOINT_SHA=cceb7c464ab6fe7346a8627fabf3452fce1d3815a7d95f17fcb279036452b08c
python backend/export_bifor_onnx.py --checkpoint /path/to/bifor.pth --sha256 "$CHECKPOINT_SHA" --output ./private-segments
MANIFEST=$(sha256sum ./private-segments/manifest.json | cut -d ' ' -f 1)
# CI-verified manifest SHA: c2d35d3e4f14e4e822356297b35fab1c9f5db2c1d453c945b6661c18206e4c36
test "$MANIFEST" = c2d35d3e4f14e4e822356297b35fab1c9f5db2c1d453c945b6661c18206e4c36
mkdir -p ./private-demo
cp /path/to/bifor-demo-showcase-source.sqlite3 ./private-demo/bifor-demo-showcase-e2e.sqlite3
docker build -f backend/Dockerfile.low-memory -t shelter-low-memory .
docker run --rm --name shelter-budget --memory=512m --memory-swap=512m --cpus=0.1 --pids-limit=256 -p 127.0.0.1:8001:8001 \
  -v "$PWD/private-demo:/demo" -v "$PWD/private-segments:/models:ro" \
  -e SHELTER_DB_PATH=/demo/bifor-demo-showcase-e2e.sqlite3 -e SHELTER_UPLOAD_DIR=/demo/uploads \
  -e SHELTER_BIFOR_ENABLED=1 -e SHELTER_BIFOR_ISOLATED_ACK=1 -e SHELTER_BIFOR_SYNTHETIC_ACK=1 \
  -e ADOPTION_EXPERIMENTAL_ENABLED=1 -e ADOPTION_SHOWCASE_ENABLED=1 -e ADOPTION_SHOWCASE_ISOLATED_ACK=1 \
  -e SHELTER_LOW_MEMORY_MODE=1 -e SHELTER_MEMORY_LIMIT_MIB=512 -e LLM_ENABLED=0 \
  -e SHELTER_BIFOR_CHECKPOINT_SHA256="$CHECKPOINT_SHA" -e SHELTER_BIFOR_ONNX_DIR=/models -e SHELTER_BIFOR_ONNX_MANIFEST_SHA256="$MANIFEST" shelter-low-memory
```
Run `npm --prefix frontend ci` and `npm --prefix frontend run dev` separately. Open http://127.0.0.1:8000 (local demo only). The container exposes only loopback and uses one ASGI worker. The default local demo password is not a production credential. Never upload the checkpoint, exported weights, original production DB or secrets. Do not activate public deployment using this local-demo command. Render release requires verified permitted build asset delivery, actual authorization, secure auth and provider-specific acceptance; ephemeral data loss on restart is accepted only for the disposable demo. The current Render build command does not install the opt-in native runtime dependencies. No provider setting has been changed.

### 2026-12-06 — owner narrows online release to XGBoost only
- Owner explicitly requests remove BIFOR from current deployment scope and bring XGBoost online. Preserve archived BIFOR code/tests and original 162 records; no BIFOR routes mounted in ADOPTION_ONLY_MODE except disabled compatibility status (frontend normal intake), no weights, no embeddings, no model re-training. Reuse already licensed CC BY source-only artifact 15937163661 from run 47532224685: 80 source labels, 240 original crop photos, synthetic care, no vector/checkpoint. Materialize audited small seed on existing development branch with source hashes, per-photo digest and attribution, then validate exact new PR and isolated DB auto-provision. Dedicated adoption-only-demo-*.sqlite3 path, fail closed on incompatible DB, no overwrite, no fallback to original DB. Existing XGBoost model-only archive and screening/ranking reused; retain low-memory runtime, one worker, bounded batches and process eviction. Public display is noncommercial academic synthetic demo only; not live clinical eligibility. Current Render build updated by owner, latest deploy failed because low-memory mode lacked separate DB; previous live deployment remains. No paid API, no new BIFOR weights, no persistence requirement. Graphify source 6a1f9de verified generated/docs only; consulted frontend-backend-api and transaction-safety, actual main/adoption routes/seed/low-memory runtime, UI, tests and workflows. Token/time unavailable. Await exact seed and CI before release.

### PR #26 — source-only seed materialized and operational audit repair
- Seed preparation workflow 47541182502/job 145739580596 SUCCESS, verified CC BY source-only SQLite from run 47532224685; 80 source labels, 240 source images, no vectors; tracked 2695168 bytes, SHA256 bb1165f73668f90178de19b28a4fb3f8341c694c71f59c1cb95586f22c0bf4e6, binary blob d198747f3f286db934b3a8c286000d942336a803, source commit 1b858542. New PR #26 on same branch. First document audit failed due outdated active PR 24; update active PR to 26 and explicit care/deployment source coverage; retain unchanged operational/strict review gates. Add ordinary browser intake proof and live-mode health marker, read-only live provider smoke (uses existing demo auth or owner-supplied secret, no secret prints). No BIFOR model downloaded or stored for source seed preparation. Model-only XGBoost academic/noncommercial demo owner scope; no real clinical claim. Deployment path /tmp/adoption-only-demo-80.sqlite3, opt-in ADOPTION_ONLY_MODE=1 and SHELTER_BIFOR_ENABLED=0, explicit existing acknowledgment. No persistent storage or paid upgrade. New exact head CI required.

### PR #26 — XGBoost-only capacity proof and release configuration
- Source ea269c60a2d7781282b1b91c0abf8749d9680b01: actual constrained workflow 47541706460/job 145741197014 SUCCESS. Original source seed (80 dogs/240 photos, CC BY, synthetic care; no BIFOR vectors), seven viewport widths 320/360/390/768/1024/1280/1440, 16 answer combinations, normal new intake, no BIFOR inference endpoints, original 80 rows unchanged by read-only recommendations, unreviewed new dog excluded, RBAC and FK checks passed. 512 MiB hard cap (536870912 bytes), zero swap, cgroup peak 179679232 bytes (171.36 MiB), oom 0/oom_kill 0/max 0. 0.1 CPU 80 native XGBoost recommendations HTTP 200 in 17.322s, actual batches 32/32/16, sampled working set 164.9 MiB, worker eviction logged. No BIFOR weight or vector in deployed-mode seed; original tracked DB and model archive unchanged. Earlier dual-model legacy test at 399a2ad5 (47541596421/job 145740851187) also passed, as preserved research regression only. Latest code 5a7778d299e9e7c30b4e052cd00ba78c8f124215 changes only lazy source-validation imports versus accepted XGBoost-only execution code; latest legacy adoption workflow 47542133107 succeeded, document audit succeeded. Latest exact-source run 47542133034 and remaining ordinary CI require terminal verification. Graphify generated head a51716d4cda52b4fe4a74fb19efdd4c927fd2f8e has only generated changes (compare verified); docs receipt adds no runtime changes.
- Current Render production owner-configured dependencies/start command already correct, last user configuration deploy dep-dca38d0m7kps739sllq0 failed because previous dual-model mode lacked DB; previous live service retained. Do not turn on a nonexistent BIFOR checkpoint. For authorized PR #26 XGBoost-only demo, after ALL exact functional and current docs CI pass, stage Render environment with deploy=false and merge without force so one automatic deploy occurs. Set ADOPTION_ONLY_MODE=1, SHELTER_DB_PATH=/tmp/adoption-only-demo-80.sqlite3, ADOPTION_EXPERIMENTAL_ENABLED=1, ADOPTION_SHOWCASE_ENABLED=1, ADOPTION_SHOWCASE_ISOLATED_ACK=1, SHELTER_BIFOR_ENABLED=0, SHELTER_BIFOR_ISOLATED_ACK=0, SHELTER_BIFOR_SYNTHETIC_ACK=0, SHELTER_LOW_MEMORY_MODE=1, SHELTER_MEMORY_LIMIT_MIB=512, WEB_CONCURRENCY=1, OMP_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1, MKL_NUM_THREADS=1, NUMEXPR_NUM_THREADS=1. No BIFOR checkpoint/ONNX vars required; seed is automatically copied from tracked audited source-only file on clean start, existing valid demo is not overwritten. Persistence waived for disposable demo. Preserve other env keys and original DB, no paid plan, no model retraining. After main, check provider deploy for exact SHA and workflow XGBoost-only live provider smoke, including actual recommendation response and Vercel proxy; no clinical or public unrestricted real-data claim. Until then do not claim live activation. Default existing demo password is not suitable for real deployment; retain owner credentials. Source-only research/academic model use, original model archive as previously approved.

## XGBoost-only online mode (PR #26)

BIFOR inference is retired from the online demo mode, not erased from the archived research code. There is no requirement to set SHELTER_BIFOR_ONNX_DIR, SHELTER_BIFOR_CHECKPOINT_SHA256 or SHELTER_BIFOR_ONNX_MANIFEST_SHA256. The app initializes an isolated, disposable copy of the audited tracked seed automatically; existing original shelter databases are never overwritten. Set the environment above only on the authorized synthetic-demo deployment. The normal intake flow is available; newly entered dogs without verified source/eligibility evidence are not automatically eligible for model ranking. The model remains noncommercial academic research demonstration, not approval of clinical or adoption decisions. Render uses the already configured build `pip install -r backend/requirements.txt -r backend/requirements-adoption-speed.txt -r backend/requirements-low-memory.txt` and single-worker start. No persistence guarantee and no paid plan. Live verification must pass after merge; see the [capacity workflow](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47541706460).

### Isolated adoption cache refresh and structured browse candidate (2026-12-06)
After a successful mutation already covered by incremental consistency refresh, the explicitly opted-in low-memory adoption-only showcase warms the same versioned feature cache from current verified source profiles. Identical feature tuples do not start a native worker; unknown or unreviewed animals remain excluded. A refresh failure leaves the committed business action intact and the next read can retry; no production database or permanent storage is implied. `POST /api/adoption/browse` retains its existing visual-only `query` and optionally accepts validated `required_filters` (dewormed/vaccinated/sterilized yes/no, health healthy/injured, species dog/cat). Required care facts are applied deterministically before CLIP ranking, with zero LLM calls. Existing interactive local checkbox filtering remains unchanged. This does not implement unrestricted text-to-structured extraction or an authorized Gemini fallback. CI and provider verification pending.

### Controlled natural-language care criteria (candidate)
`criteria_text` is an optional separate field on the existing browse request and UI. The deterministic parser in `adoption_priority_policy.py` recognizes complete bounded Chinese or English care clauses and conjunctions, merges with explicit `required_filters`, and rejects unknown, contradictory, partial or OR clauses with HTTP 422. `query` stays the visual-only CLIP description. No condition is silently ignored; explicit `不限` cannot relax a separately supplied mandatory filter. Unknown care facts still do not imply eligibility. No external LLM, data mutation or model retraining. A future approved structured proposal fallback must use the existing budget/approval transport, validate coverage and ask for clarification on ambiguity; no automatic model calls or execution currently enabled. New fixture and native API tests pending.

#### Derived score lifecycle candidate
After a successful full live refresh in the existing explicitly isolated adoption-only mode, delete only obsolete score rows in the disposable sidecar: old model digests and feature keys no longer needed by verified active profiles. The same cross-process lock and SQLite transaction guard cleanup. A missing sidecar creates no new files; a failed refresh does not prune. SQLite reuses freed pages; no production DB, packaged seed, backup or photo is deleted. Search reports schema version and zero LLM fallback attempts; separate controlled criteria and appearance fields remain authoritative. Native tests cover stale rows, failed refresh, current rows and mixed query parity; full CI pending.


### 2026-12-06 — local photo inventory (candidate, read-only)
`care_photos.inventory_local_photos` accepts an explicitly owner-approved local namespace and dedicated query-only SQLite snapshot. It reports direct references, conservative retained text/JSON matches, recent and unobserved entries, and unknown coverage; never deletes or authorizes deletion. Remote storage, symlinks/hardlinks, incomplete schema/scan and resource limits fail closed. No runtime job/API enabled. A shared writer lock, namespace ownership, complete reference proof, race/identity recheck and recoverable quarantine are still prerequisites for any deletion. Fixture tests `test_recovery_photo_inventory.py` (8/8 passed locally, exact original source blob 542798ff7db7e5624f8bd5a187b612cfde55cdfe; no production data). Existing reversible-care CI discovers `test_recovery*.py`.

### 2026-12-06 — M2/M6 isolated safety candidate
Adoption policy validates explicit filter keys/types/values and bounded normalized clauses; ambiguous/conflicting input never invokes a model. A mockable one-call proposal gate preserves every clause in order, independently verifies recognized clauses, and returns only an unconfirmed candidate for unknown paraphrases. It has no API/LLM activation; existing deterministic search remains authoritative.
Manual photo quarantine shares `BEGIN IMMEDIATE` with the existing report/amendment writer transactions. It requires explicit offline acknowledgment, approved exclusive local namespace, complete scan without missing direct keys, age and bounded SHA-256/inode CAS, then fsyncs a receipt before same-filesystem rename. Restore is no-overwrite and idempotent after an interrupted link. Shared storage, remote storage, incomplete reference scans, existing WAL readers or changed namespace are not covered; no production activation, scheduler or permanent purge. Local fixtures 15/15 semantic policy and 20/20 photo tests passed; full CI pending.

### 2026-12-06 — M2 manual clause confirmation and M6 process interruption (candidate)
Manager-only isolated adoption search exposes a read-only criteria preview. Known clauses are locked; unknown clauses need explicit controlled-language replacement, with original clause count/order and known restrictions revalidated by the browse API before any ranking. Ambiguity and contradiction fail closed; cancel/edit does not execute search. No external provider is enabled; a mocked adapter only proposes unconfirmed text. Child-process termination after quarantine rename and restore link is exercised on temporary storage; a WAL reader can coexist with the writer gate, so an offline exclusive namespace is still mandatory. Exact candidate CI and screenshots pending; no production data touched.

Actual isolated authenticated CLIP/XGBoost HTTP and 390px browser review parity added to the existing native suite; no extra workflow or external model. Pending exact candidate CI.

### 2026-12-06 — owner-selected automatic photo inventory only
The owner chooses read-only inventory, not moving/quarantine/deletion. Candidate uses the existing bounded local care-photo scanner, opt-in SHELTER_PHOTO_INVENTORY_ENABLED=1 with explicitly configured SHELTER_DB_PATH and SHELTER_UPLOAD_DIR. A successful authenticated manager schedule overview opportunistically attempts a scan at most once per 24 hours per process; a sleeping service does not run scans, and restart/multiple workers do not share the interval. No timer, model calls, report files, directory creation, photo content reads or automated file mutations; aggregate status/count/bytes only in application logs. SQLite opens mode=ro/query_only with bounded cells/text/entries and SQL progress deadline; filesystem calls are not guaranteed a hard wall-clock limit. Unknown references and incomplete scans never prove orphan status. Only local UUID care-photo keys are covered; embedded, remote and source-model photos are not covered. Historical manual recovery remains disabled and is not part of this release scope. Exact candidate CI and actual runtime configuration pending.

## V8 隔離展示資料與請假處置

使用現有 Adoption-only 啟動方式，設定 `ADOPTION_ONLY_MODE=1`、
`ADOPTION_SHOWCASE_ISOLATED_ACK=1`、`SHELTER_V8_DEMO_ENRICH=1` 和
`LLM_ENABLED=0`，並將 `SHELTER_DB_PATH` 指向尚未存在的獨立
`adoption-only-demo-*.sqlite3`。首次建立副本時沿用 80 個已稽核 Austin 別名，
保留原始來源、動物 ID 與照片。新建的 V8 隔離副本在同一交易驗證並填入
固定 80 筆外觀描述（`backend/adoption_assets/shelter_v8_animal_descriptions.json`），
既有資料庫及人工編輯內容不會在重新啟動時覆寫。展示行政及健康狀態透過既有任務規則產生
250 個初始照護任務。展示狀態為合成資料，領養排序不代表資格或核准結果。

初始化完成後，以同一資料庫執行照片及文字描述交換：

```sh
python backend/tools/animal_descriptions.py export "$SHELTER_DB_PATH" /tmp/animal-appearance
python backend/tools/animal_descriptions.py import "$SHELTER_DB_PATH" /tmp/descriptions.json
python backend/tools/animal_descriptions.py import "$SHELTER_DB_PATH" /tmp/descriptions.csv
```

匯出目錄必須尚未存在。清單 `animals.json` 附照片相對路徑與 SHA256，照片
可依路徑交給外部模型。匯入 JSON 陣列或 UTF-8 CSV，兩者都使用
`animal_id` 和 `description`，可附 `name` 核對。描述最多 1000 字元。
分批匯入可用，任一列驗證失敗會回滾整批。內容完全相同可安全重試；
已有不同描述請透過動物編輯頁修改。僅接受已初始化且具 Austin 別名表
的獨立展示資料庫。

請假設定若影響已排工作，原視窗顯示受影響清單與處置按鈕。放回任務池
只解除指派。自動改派從請假日搜尋未來 28 個日曆日，以照護期限限制
候選，並優先將同一員工的工作分配至上午、下午與後續工作日。若逐筆安排遇到
衝突，沿用既有求解器檢查整批可行性，並以軟性目標降低同一員工同一
半日的重複安排、優先較早的合法位置；時間上限內的可行解不代表全域最佳解。遇到固定
任務或找不到合法位置，整筆交易回滾，原視窗保留選擇與錯誤訊息。


## 2026-12-11 — 隔離展示歷史分析與現行照護資格

此節記錄 `handoff/cloud-acceptance-20261210` 的候選程式契約，不取代正式照護、入所、交易或研究驗收要求。使用者授權：同一合成展示犬及同一入所／來源身分，即使模型輸入特徵變更，仍顯示原本 XGBoost 分數和 SHAP，標記 `stale`（歷史分析，未重新預測）。`backend/offline_adoption.py` 的 `historical_input_matches` 核對固定 synthetic marker、來源身分、原始特徵摘要、原始輸入摘要及模型 SHA；已分析列在不符時不得沿用。新動物或不同入所／來源不得套用舊分數。領養問卷及排名依目前物種、品種、照護與接受條件篩選；合資格的歷史分數可參與排名。一般空查詢可展示不合資格的歷史結果，不能視為領養核准；外觀查詢及問卷推薦維持各自資格限制。凍結前端詳情頁已有 stale 提示，卡片可顯示非空歷史分數；仍須實際 HTTP／瀏覽器證明。

原生資源佇列沿用 SQLite sidecar 與 lease fencing；只有純派工運算的內部 payload/result 可持久化，CLIP/翻譯請求及結果不得落盤。完成事件 `native_queue_completed` 只記 allowlisted kind、實際等待毫秒與嘗試數，排除 execute 時間（含失敗嘗試），不含私密輸入、識別或結果。量測工具 `scripts/measure_resource_queue_evidence.py` 的 `--require-native-wait` 為實際佇列等待證據嚴格模式，不以 HTTP 排隊代替。既有混合負載候選 Patch 的「stale 一律排除／分數為 null」為舊測試期待，須修正後再驗證；安全與資源門檻維持。隔離證據與歷史 CI 不等於現行完整驗收。


### 2026-12-11 — 歷史分析展示與未知照護邊界

同一來源／入所且已核對的歷史分數，在疫苗、驅蟲或絕育狀態變為 unknown 時仍保留於一般無外觀查詢名冊（排在合資格推薦之後，顯示 stale）；不可進入問卷推薦或外觀搜尋，明確照護篩選與離所排除仍有效。照護狀態重新符合條件時，原歷史分數可再參與排名。未重算分析，無資料寫入。新增獨立記憶體 SQLite 及實際排名函式的政策邊界回歸；固定歷史資產的完整 HTTP／模型驗收另計。
