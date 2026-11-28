# Hybrid Agent 最終研究報告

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
