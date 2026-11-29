# 技術決策

- D-01。第一階段按工作項目合併各類結果與操作變體，共 15 家族。使用整組分派維持 94／38／57。
- D-02。以 Git 提交與 Actions Artifacts 保管可重建的里程碑。本機 checkpoint 保存提交、推送及 Run ID 當下的資訊，下一次合理提交一起保存。
- D-03。純追蹤文件允許 `[skip ci]`。PR 路徑篩選可能依累積差異判斷，因此不能只依新提交檔案類別推斷 workflow 會跳過。
- D-04。API 台帳以 Run／attempt 為索引，先保留額度再呼叫。尚未取得最終遙測的已保留額度不釋出。

- D-05。以 request-local ContextVar 收集模型預約後實際嘗試。路由與子查詢共用同一輪 trace；未回報 Token 的嘗試以 null 保存，provider modelVersion 與請求模型名稱分別記錄。

- D-06。任務圖用正式回報及任務關聯，依入所日期、狀態及角色過濾。聊天唯讀路徑不產生任務；員工日程等正式 API 原流程保留。指派診斷與正式 PATCH 共用同一套實際資格、技能、休息、時段及工時驗證。

- D-07。沿用需求群組 ID 建立八份獨立規格，以主計畫保存可取得要求、版本和依賴，以矩陣索引證據。

- D-07。2026-11-29 查 Gemini 3.1 Flash-Lite Standard 官價：每百萬文字輸入 USD 0.25、輸出含 thinking USD 1.50。保守估 3,000 輸入＋512 輸出、每輪最多一嘗試；一／二／三完整配對預留分別 1,332／2,664／3,996 次，USD 2.021976／4.043952／6.065928。三次超雙上限。無已對帳歷史時所有組皆禁止，真正估計上限由 Git 按受驗 SHA、Run、attempt 綁定預留，未花用或失聯額度不回收。https://ai.google.dev/gemini-api/docs/pricing#gemini-3.1-flash-lite

- D-08。付費 workflow 用中途只讀同步的指定分支 Git SHA 保存配置，驗證同一 ledger 每份既有 allocation 在後續 Git 文件均保留且內容相同，不接受歷史用量或來源重置。真實工作在普通 PR skipped，未知額度仍保持拒絕。
