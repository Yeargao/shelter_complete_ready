# 資料品質核對、照片比對與手機介面

> **歷史版本／研究紀錄（非現行操作規格）**：保留本文件原始時點、命令與結果供稽核。現行功能、安裝方式、權限、異常回報、部署政策及驗收狀態請以 [README.md](README.md)、[CHECKPOINT.md](CHECKPOINT.md) 與其指向的權威來源為準。不可依本文的舊收回、重置或模型部署指令操作正式資料。

管理者從健康行政核對、資源配置、動物詳細資料使用資料核對，從新增動物及動物詳細資料使用照片比對。既有 LightGBM / CatBoost 不參與這些工具。

## 功能與限制
- 資料品質：檢查疫苗日期、驅蟲紀錄、健康狀態與未結案異常，以及資源設定；Isolation Forest 只處理至少 20 筆且有足夠變異的同物種數值組。資料是設定／估算而非實測；所有結果均需人工核對。可選擇啟用 Gemini 文字矛盾核對。
- 照片：比對目前可讀的任務照片與資料庫內嵌圖片（最多 80 張），包含已離所動物。可設定本機 CLIP；預設使用感知雜湊及色彩特徵。為防止任意 URL 存取，外部網址不由伺服器抓取，會顯示略過數。相似分數非身份機率，不能自動合併動物。沒有照片時如實顯示無法比對。
- 手機：680px 以下切換頂部可捲動導覽、觸控按鈕與照護任務清單；保留管理者日曆及原有手動指派表單，桌面版維持原布局。

## 選用 Gemini 文字核對與本機 CLIP
現有服務可以直接執行本機降級功能，沒有新模型下載或外部費用。若允許將照護備註傳到 Gemini，必須同時設定 LLM_ENABLED=1、LLM_DATA_APPROVED=1、SHELTER_AI_NOTES_APPROVED=1、GEMINI_API_KEY，並確認模型可用與配額。此設定會讓經授權的備註離開伺服器。不得為未授權真實資料開啟。圖片不傳外部服務。

記憶體受限的 Render 主機建議不安裝本機 CLIP 依賴、不設定 SHELTER_CLIP_MODEL_DIR，保留預設影像特徵比對。若要使用本機預訓練模型，在後端主機的 Python 環境安裝以下選用依賴並預先下載模型（需要網路與磁碟空間）：

    cd backend
    python -m pip install -r requirements-ai-local.txt
    python -c "from transformers import CLIPModel,CLIPProcessor; m='openai/clip-vit-base-patch32'; CLIPModel.from_pretrained(m).save_pretrained('local-models/clip'); CLIPProcessor.from_pretrained(m).save_pretrained('local-models/clip')"

PowerShell（從 backend 啟動）：

    $env:SHELTER_CLIP_MODEL_DIR = (Resolve-Path ./local-models/clip).Path
    python -m uvicorn main:app --host 127.0.0.1 --port 8001

模型需由部署者自行配置；不將模型檔或 API key 提交 GitHub。可在 照片比對區塊看到實際使用模式。建議先用示範資料檢查模型記憶體、影像誤匹配。若需要在手機與電腦同一區網測試，Vite 使用 npm run dev -- --host 0.0.0.0，再以電腦區網 IP:8000 開啟；正式網站同一網址即可。

## 驗收
從專案根目錄：

    python -m unittest discover -s tests -p test_ai_tools.py -v
    python -m unittest discover -s tests -p test_weekly_schedule.py -v
    cd frontend
    npm ci
    npm run build

手動驗收：以管理者與照護人員登入，測試資料權限、無備註／無照片、降級提示、原有排程，並在 390px、680px、1280px 視窗確認導覽、回報、表單及日曆。
