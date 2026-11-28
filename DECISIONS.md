# 技術決策

- D-01。第一階段按工作項目合併各類結果與操作變體，共 15 家族。使用整組分派維持 94／38／57。
- D-02。以 Git 提交與 Actions Artifacts 保管可重建的里程碑。本機 checkpoint 保存提交、推送及 Run ID 當下的資訊，下一次合理提交一起保存。
- D-03。純追蹤文件允許 `[skip ci]`。PR 路徑篩選可能依累積差異判斷，因此不能只依新提交檔案類別推斷 workflow 會跳過。
- D-04。API 台帳以 Run／attempt 為索引，先保留額度再呼叫。尚未取得最終遙測的已保留額度不釋出。

- D-05。以 request-local ContextVar 收集模型預約後實際嘗試。路由與子查詢共用同一輪 trace；未回報 Token 的嘗試以 null 保存，provider modelVersion 與請求模型名稱分別記錄。
