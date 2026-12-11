# Shelter 本地離線領養分析操作手冊

基準為 `51c902058b984cd9519503306c6439e3cb973255`，已包含 PR #38、#39。成果在本地工作樹 `improve/offline-analysis-resource-management`。測試證據與合成副本位於 Git 忽略的 `frontend/.evidence/`。

## 核對版本與安裝

首次下載才執行 clone。已有工作區直接核對目前分支與變更。本機候選變更保存在既有工作區。

```powershell
# git clone https://github.com/Yeargao/shelter_complete_ready.git C:\Users\LF24\shelter_complete_ready-local
Set-Location C:\Users\LF24\shelter_complete_ready-local
git --version
python --version
node --version
npm.cmd --version
git status -sb
git rev-parse HEAD
git branch -a
gh api repos/Yeargao/shelter_complete_ready/branches/main --jq .commit.sha
gh api 'repos/Yeargao/shelter_complete_ready/pulls?state=open' --jq '.[] | [.number,.head.sha]'
# 只在乾淨的首次 clone 建立分支
# git switch -c improve/offline-analysis-resource-management 51c902058b984cd9519503306c6439e3cb973255
$Work = Join-Path (Get-Location) 'frontend/.evidence/local-run'
New-Item -ItemType Directory -Force $Work | Out-Null
python -m venv "$Work/runtime"
python -m venv "$Work/offline"
$RunPy = "$Work/runtime/Scripts/python.exe"
$OffPy = "$Work/offline/Scripts/python.exe"
& $RunPy -m pip install -r backend/requirements.txt
if ($LASTEXITCODE) { throw 'Runtime install failed' }
& $OffPy -m pip install -r research/adoption/requirements-speed-native.txt
if ($LASTEXITCODE) { throw 'Offline install failed' }
npm.cmd --prefix frontend ci
if ($LASTEXITCODE) { throw 'Frontend install failed' }
& $RunPy -c "import importlib.util as u; assert all(u.find_spec(n) is None for n in ('xgboost','shap'))"
```

## 備份、離線運算、匯入

以下使用公開合成 80 犬種子。實際營運資料須有經授權的本地副本和既有核准映射，才可使用 `--review $VerifiedManifest --review-sha $VerifiedDigest`。匯入前停止目標副本寫入程序。SQLite Online Backup 保留已提交的 WAL 內容。失敗時保留備份，以新檔重跑。

```powershell
$Stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$Source = (Resolve-Path 'backend/adoption_assets/adoption_only_seed.sqlite3').Path
$Backup = Join-Path $Work "source-$Stamp.sqlite3"
$Analysis = Join-Path $Work "adoption-only-demo-analysis-$Stamp.sqlite3"
$Target = Join-Path $Work "adoption-only-demo-target-$Stamp.sqlite3"
$env:OMP_NUM_THREADS='1'
Get-FileHash backend/adoption_assets/adoption_speed_model_only.zip -Algorithm SHA256
& $OffPy scripts/offline_analysis.py backup $Source $Backup
if ($LASTEXITCODE) { throw 'Backup failed' }
& $OffPy scripts/offline_analysis.py analyze --repo . --source $Backup --output $Analysis
if ($LASTEXITCODE) { throw 'Analysis failed' }
& $RunPy scripts/offline_analysis.py verify $Analysis
if ($LASTEXITCODE) { throw 'Analysis validation failed' }
& $RunPy scripts/offline_analysis.py backup $Backup $Target
if ($LASTEXITCODE) { throw 'Target backup failed' }
& $RunPy scripts/offline_analysis.py merge $Analysis $Target
if ($LASTEXITCODE) { throw 'Merge failed' }
& $RunPy scripts/offline_analysis.py verify $Target
if ($LASTEXITCODE) { throw 'Import validation failed' }
Set-Content -LiteralPath "$Work/selected-db.txt" -Value $Target
```

預期 80 筆已分析、0 筆不可用與完整性及外鍵檢查均為 ok。模型 SHA256 為 `d0ef93fc38ecef719fc5303ba53b752a5adae8d608ac4bdbe067e6e0e6dd3c49`。`offline_adoption_analysis` 以動物 ID 為主鍵及外鍵，記錄模型與特徵摘要、分析時間、0–4 指數、原始輸出、raw margin、SHAP 基準值與各特徵貢獻。匯入驗證對應動物、入所、來源與特徵摘要。任一資料不符即整批回滾。重新匯入相同結果為冪等。動物名稱改變仍可讀取原本分析。同一合成展示犬、相同入所及來源身分的模型特徵變更時，保留舊分數與 SHAP 並標記 stale；不同入所或來源身分、未分析新動物不得沿用其他歷史結果。現行照護資格仍依目前資料判斷。

## 本機啟動

在已設定變數的後端終端機執行。以下只使用上述合成副本。

```powershell
$env:SHELTER_DB_PATH=(Get-Content "$Work/selected-db.txt" -Raw).Trim()
$env:SHELTER_UPLOAD_DIR=Join-Path $Work 'uploads'
$env:ADOPTION_ONLY_MODE='1'
$env:ADOPTION_SHOWCASE_ISOLATED_ACK='1'
$env:ADOPTION_EXPERIMENTAL_ENABLED='1'
$env:ADOPTION_SHOWCASE_ENABLED='1'
$env:LLM_ENABLED='0'
$env:LLM_DATA_APPROVED='0'
$env:GEMINI_API_KEY=''
$env:GOOGLE_API_KEY=''
$env:SHELTER_BIFOR_ENABLED='0'
$env:SHELTER_LOW_MEMORY_MODE='0'
$env:SHELTER_CLIP_ENABLED='0'
$env:SHELTER_REQUIRE_OBJECT_STORAGE='0'
$env:SHELTER_PHOTO_BUCKET=''
$env:SHELTER_AUTH_PASSWORDS=''
& $RunPy -m uvicorn main:app --app-dir backend --host 127.0.0.1 --port 8001 --workers 1
```

在第二個終端機啟動前端。

```powershell
Set-Location C:\Users\LF24\shelter_complete_ready-local
$env:VITE_SHELTER_DEMO='false'
$env:VITE_API_URL=''
npm.cmd --prefix frontend run dev
```

在第三個終端機檢查。

```powershell
Invoke-RestMethod http://127.0.0.1:8001/healthz
Invoke-RestMethod http://127.0.0.1:8000/healthz
Start-Process http://127.0.0.1:8000/adoption
```

既有本機展示管理者密碼為 `01`，照護人員為 `02`。管理者可進入 `/adoption/:id` 查看分析，動物管理仍使用 `/animals/:id` 及既有離所流程。資源配置由使用者按鈕觸發重新派工預覽，套用前使用既有確認流程。

## 測試與證據

在未繼承展示資料庫環境的 PowerShell 執行。預期離線套件 6 項全部通過。Linux 再執行容器驗收。

```powershell
Set-Location C:\Users\LF24\shelter_complete_ready-local
$Work = Join-Path (Get-Location) 'frontend/.evidence/local-run'
$RunPy = "$Work/runtime/Scripts/python.exe"
$OffPy = "$Work/offline/Scripts/python.exe"
$env:LLM_ENABLED='0'
$env:LLM_DATA_APPROVED='0'
$env:GEMINI_API_KEY=''
$env:GOOGLE_API_KEY=''
$env:OMP_NUM_THREADS='1'
& $OffPy -m pip install -r backend/requirements.txt
& $OffPy -m unittest discover -s tests -p test_offline_adoption.py -v
if ($LASTEXITCODE) { throw 'Offline acceptance failed' }
foreach ($Suite in @('test_adoption_paging.py','test_adoption_snapshot.py','test_adoption_priority_policy.py','test_animal_paging.py','test_resource_initial_dispatch.py','test_resource_admission.py','test_cold_start.py','test_weekly_schedule.py','test_resource_dispatch_ledger.py','test_resource_solver_bridge.py','test_local_schedule_control.py')) {
    & $RunPy -m unittest discover -s tests -p $Suite -v
    Write-Host "$Suite exit=$LASTEXITCODE"
}
& $RunPy tests/test_agent_live_api.py
node frontend/node_modules/typescript/bin/tsc --noEmit --project frontend/tsconfig.json
npm.cmd --prefix frontend run test
npm.cmd --prefix frontend run build
Push-Location frontend
npx.cmd playwright install chromium
node node_modules/@playwright/test/cli.js test
Pop-Location
git diff --check
python scripts/graphify_retrieval.py verify
python scripts/document_sync.py --base origin/main --output "$Work/document-operational.json" --operational-check
python scripts/document_sync.py --lifecycle-scan --lifecycle-changed --lifecycle-maintenance
git status --short
```

基準紀錄在 `frontend/.evidence/local-baseline-51c9020/`。修改前 HTTP 13 項與四套後端測試共 38 項通過。候選紀錄在 `frontend/.evidence/local-candidate/`。離線整合 6 項、HTTP 13 項、cold-start 3 項、Vitest 3 項及 TypeScript 通過。實際 80 筆合成犬的預測與原基準程式最大絕對誤差為 0，SHAP 加總最大絕對誤差為 0.0000012262。本機 Uvicorn 的 loopback 驗證包括健康檢查、登入、實際瀏覽分頁與八項 SHAP 貢獻。既有 SQLite 快照測試在 Windows 替換仍被開啟的檔案時有一項錯誤。週間排程 146 項有兩項錯誤，分別為 SQLite 檔案鎖及 Windows 缺少 fcntl。既有 ledger 的 11 項 Linux 測試在 Windows 跳過。

若 Windows 受管環境拒絕 esbuild 讀取父目錄，可用此處已驗證的 Node 26 指令，直接載入同一份 Vite 設定。

```powershell
Push-Location frontend
@'
import config from './vite.config.ts';
import {build} from './node_modules/vite/dist/node/index.js';
await build({...config, configFile:false, build:{outDir:'.evidence/local-run/direct-build'}});
'@ | node --input-type=module
@'
import config from './vite.config.ts';
import {startVitest} from './node_modules/vitest/dist/node.js';
const ctx = await startVitest('test', [], {watch:false, config:false}, {...config, configFile:false});
await ctx?.close();
'@ | node --input-type=module
Pop-Location
```

Docker daemon 未連線。Linux 512 MiB/no-swap 與 0.1 CPU 的配對實測待執行。Linux Docker 可用時，使用原交接 RUNBOOK 第 6 節的相同資料與上限，從獨立基準副本及候選建置。候選依賴檢查如下。

```powershell
docker info --format '{{.OSType}}'
docker build -f backend/Dockerfile.low-memory -t shelter-local-candidate .
if ($LASTEXITCODE) { throw 'Candidate container build failed' }
docker run --rm shelter-local-candidate python -c "import importlib.util as u; assert all(u.find_spec(n) is None for n in ('xgboost','shap'))"
```

現行隔離展示路徑已改讀結果。歷史研究路徑另需 `SHELTER_OFFLINE_ADOPTION_RESEARCH=1` 與既有隔離條件，歷史線上 XGBoost benchmark 使用固定基準版本。下面的本地資源佇列續驗記錄目前完成範圍。現有 diff 為本地成果，候選沒有 PR、CI 或部署。

可檢閱檔案以 `git diff --name-only` 與 `git ls-files --others --exclude-standard` 的輸出為準。測試日誌、圖片、wheel、SQLite、憑證與本地環境留在忽略的證據區。受保護的截圖與研究門檻沿用原規格。

## 本次瀏覽器取證方式

前後版使用同一 Chromium、測試資料與字型 fixture。基準從固定 SHA 匯出前端，候選用現行工作樹。Windows 上使用同一 Vite 設定直接建置。兩邊各有 14 個導入重複偵測與領養搜尋、篩選案例，在 320、360、390、768、1024、1280、1440 px 的個別通過紀錄。各版本的 `screenshots/` 有 PNG 和同名 JSON。登入保護截圖的 參考檔未在本機提供，因此保護比對待完成。

以下重跑既有本地證據區內的配對執行器。該執行器使用預先打包的 SPA 與原有 Playwright 測試，不更新參考圖。

```powershell
Push-Location frontend
$Candidate = (Resolve-Path '.evidence/local-candidate').Path
$Baseline  = (Resolve-Path '.evidence/local-baseline-51c9020').Path
$env:PLAYWRIGHT_CHROMIUM_EXECUTABLE='C:/Program Files/Google/Chrome/Application/chrome.exe'
$env:SHELTER_VISUAL_FRONTEND=Join-Path $Baseline 'source/frontend'
$env:SHELTER_VISUAL_BUILD=Join-Path $env:SHELTER_VISUAL_FRONTEND '.evidence/direct-build'
$env:SHELTER_PAIRED_OUTPUT=$Baseline
$env:SHELTER_VISUAL_OUTPUT=Join-Path $Baseline 'screenshots-retest'
$env:SHELTER_PAIRED_PORT='4176'
node node_modules/@playwright/test/cli.js test --config .evidence/local-candidate/paired-playwright.config.ts --update-snapshots=none --grep 'adoption results|intake duplicate'
Remove-Item Env:SHELTER_VISUAL_FRONTEND
$env:SHELTER_VISUAL_BUILD=Join-Path $Candidate 'delivery-build'
$env:SHELTER_PAIRED_OUTPUT=$Candidate
$env:SHELTER_VISUAL_OUTPUT=Join-Path $Candidate 'screenshots-retest'
$env:SHELTER_PAIRED_PORT='4175'
node node_modules/@playwright/test/cli.js test --config .evidence/local-candidate/paired-playwright.config.ts --update-snapshots=none --grep 'adoption results|intake duplicate'
Pop-Location
python frontend/.evidence/local-candidate/final-live-browser.py
python frontend/.evidence/local-candidate/final-live-browser.py no-auto-dispatch.mjs
```

實際後端的 UI 測試使用 Git 忽略區中的合成副本，包含 320、360、390、412、430、768、1024、1280、1440 px 的管理卡片、離所對話框及 SHAP 圖表。此測試以同一份真實 SQLite 衍生資料驗證分析過期與尚未分析狀態，並核對桌面助理區域。產出位於 `frontend/.evidence/local-candidate/final-live-screenshots/`。紀錄見 `final-live-overlap.log`、`no-auto-dispatch-final.log` 與 `delivery-browser.log`。

## 本地資源佇列續驗

改動集中在 `backend/resource_worker_queue.py`、`low_memory_runtime.py`、`low_memory_worker.py`、`resource_priority.py`、`weekly_schedule.py`、`main.py`、`resource_dispatch_ledger.py` 與領養歷史模型的隔離入口。前台重用 PriorityGate，原生子程序重用既有 supervisor 與 Linux flock。SQLite 側車保存等待、執行、失敗與完成狀態。租約到期才可重新領取，同一執行租約只能結算一次。派工純計算可從目的資料庫旁的側車恢復，重新確認前不執行營運寫入。相同 revision 與配置共用預覽，套用仍由原有交易檢查 revision、權限和預覽行。原生結果無法保證在結果落盤前的程序崩潰期間只計算一次，恢復限無營運副作用的運算。

即時 CLIP 問句、翻譯、照片與 BIFOR 裁切不寫入側車。程序重新啟動後，這些工作須由原請求重新提交才能接回，程序內的相同並行請求可共用運算。待資源的請求維持原 HTTP 互動方式，還會受用戶端與反向代理的請求時限影響。真正無法滿足的容器配額、無法確認的 cgroup 或硬性佇列容量仍明確失敗。新側車只跟隨本地資料庫路徑存放，測試使用公開合成副本和排程技術 fixture。

```powershell
$env:LLM_ENABLED='0'
$env:LLM_DATA_APPROVED='0'
$env:GEMINI_API_KEY=''
foreach ($Suite in @('test_resource_worker_queue.py','test_resource_dispatch_ledger.py','test_resource_priority.py','test_resource_admission.py','test_resource_solver_bridge.py','test_adoption_snapshot.py')) {
    python -m unittest discover -s tests -p $Suite -v
    if ($LASTEXITCODE) { throw "Failure in $Suite" }
}
foreach ($Case in @('inventory_counts','initial_dispatch_actual_http','resource_queue_preview_and_apply_only_once')) {
    python -m unittest discover -s tests -p test_weekly_schedule.py -k $Case -v
    if ($LASTEXITCODE) { throw "Failure in $Case" }
}
python -c "import importlib.util as u; assert all(u.find_spec(n) is None for n in ('xgboost','shap'))"
git status --short
git diff --name-only
git ls-files --others --exclude-standard
git diff --check
```

Windows 用作業系統位元組鎖支援 Dispatch Ledger，Linux 仍用原 flock。Windows 不支援 POSIX 0600 的測試，該斷言僅在 POSIX 執行。Windows 快照測試先證明仍被監看的 SQLite 檔無法置換，再關閉監看連線、替換檔案並核對舊快照確實失效。週間排程的舊架構探測 fixture 明確關閉連線。

### Docker Linux 與原有 512 MiB 配對基準

在一般 PowerShell 檢查登入的 Windows 使用者可存取 Docker Desktop。若 Docker Desktop 已在執行，確認 Linux 引擎顯示 Running。Codex 目前的 managed session 即使用 Linux pipe 仍收到權限拒絕。

```powershell
docker context use desktop-linux
docker info --format '{{.OSType}}'
# 確認回傳 linux 後才執行以下命令
$Evidence = Join-Path (Get-Location) 'frontend/.evidence/local-candidate'
$BaselineRoot = Join-Path $Evidence 'container-baseline-source'
New-Item -ItemType Directory -Force $BaselineRoot | Out-Null
git archive --format=tar --output="$Evidence/container-baseline.tar" 51c902058b984cd9519503306c6439e3cb973255 backend scripts
if ($LASTEXITCODE) { throw 'Baseline archive failed' }
tar.exe -xf "$Evidence/container-baseline.tar" -C $BaselineRoot
docker build -f "$BaselineRoot/backend/Dockerfile.low-memory" -t shelter-local-queue-baseline $BaselineRoot
if ($LASTEXITCODE) { throw 'Baseline image failed' }
docker build -f backend/Dockerfile.low-memory -t shelter-local-queue-candidate .
if ($LASTEXITCODE) { throw 'Candidate image failed' }
docker run --rm shelter-local-queue-candidate python -c "from importlib.util import find_spec; assert all(find_spec(n) is None for n in ('xgboost','shap'))"
$Measure=(Resolve-Path 'scripts/measure_resource_solver.py').Path
$Common=@('--rm','--memory=512m','--memory-swap=512m','--cpus=0.1','-e','LLM_ENABLED=0','-e','SHELTER_MEMORY_LIMIT_MIB=512','-e','SHELTER_SOLVER_THREADS=1','-e','RESOURCE_FIXTURE_TASKS=84','-e','RESOURCE_FIXTURE_WORKERS=4','-e','RESOURCE_FIXTURE_TRIALS=1','-v',"${Measure}:/measure.py:ro")
$PilotReserve=@()
foreach ($Image in 'shelter-local-queue-baseline','shelter-local-queue-candidate') {
    $Pilot=docker run @Common $Image python /measure.py pilot
    if ($LASTEXITCODE) { throw "Pilot failed for $Image" }
    $Pilot | Set-Content "$Evidence/$Image-pilot.jsonl"
    $PilotReserve += [int](($Pilot | Select-String '^FIXTURE_RESERVE_MIB=') -replace '^FIXTURE_RESERVE_MIB=','')
}
$Reserve=($PilotReserve | Measure-Object -Maximum).Maximum
if ($Reserve -le 0) { throw 'Missing calibrated reserve' }
foreach ($Image in 'shelter-local-queue-baseline','shelter-local-queue-candidate') {
    docker run @Common -e "SHELTER_SOLVER_RESERVE_MIB=$Reserve" $Image python /measure.py supervised |
        Tee-Object "$Evidence/$Image-supervised.jsonl"
    if ($LASTEXITCODE) { throw "Supervised measurement failed for $Image" }
}
```

配對核對 payload SHA、任務數、CPU、案號、排程品質、cgroup 的 baseline、peak、post 和 OOM 計數。沒有新配對測量數字可報。歷史 image 為固定 SHA 的隔離比較用途，候選 image 上的套件檢查屬新正式建置約束。

### 真實 CLIP 容器

使用前段已建置的候選 image，且 `$RunPy` 與 `$OffPy` 為本手冊前段所建立的兩個 Python 環境。模型下載只含既有鎖定 SHA 的公開 CLIP 和翻譯資產。

```powershell
$Demo=Join-Path $Evidence 'container-clip-demo'
New-Item -ItemType Directory -Force $Demo | Out-Null
& $RunPy -m pip install -r backend/requirements-low-memory.txt 'playwright>=1.50,<2'
if ($LASTEXITCODE) { throw 'CLIP runtime dependencies unavailable' }
& $RunPy -c "from importlib.util import find_spec; assert all(find_spec(n) is None for n in ('xgboost','shap'))"
& $RunPy backend/clip_release.py --build --assets "$Demo/prepared"
if ($LASTEXITCODE) { throw 'Pinned CLIP assets unavailable' }
$Analysis=Join-Path $Demo 'adoption-only-demo-clip-local.sqlite3'
$VerifiedAnalysis=Join-Path $Evidence 'adoption-only-demo-analysis.sqlite3'
& $RunPy scripts/offline_analysis.py backup "$Demo/prepared/adoption-only-demo-clip-prepared.sqlite3" $Analysis
if ($LASTEXITCODE) { throw 'CLIP seed copy failed' }
& $RunPy scripts/offline_analysis.py merge $VerifiedAnalysis $Analysis
if ($LASTEXITCODE) { throw 'Verified analysis merge failed' }
& $RunPy scripts/offline_analysis.py verify $Analysis
docker run --rm -d --name shelter-clip-local --memory=512m --memory-swap=512m --cpus=0.1 -p 127.0.0.1:8001:8001 -v "${Demo}:/demo" -e SHELTER_DB_PATH=/demo/adoption-only-demo-clip-local.sqlite3 -e SHELTER_UPLOAD_DIR=/demo/uploads -e ADOPTION_ONLY_MODE=1 -e ADOPTION_EXPERIMENTAL_ENABLED=1 -e ADOPTION_SHOWCASE_ENABLED=1 -e ADOPTION_SHOWCASE_ISOLATED_ACK=1 -e SHELTER_CLIP_ENABLED=1 -e SHELTER_CLIP_ASSETS_DIR=/demo/prepared -e SHELTER_BIFOR_ENABLED=0 -e SHELTER_LOW_MEMORY_MODE=1 -e SHELTER_MEMORY_LIMIT_MIB=512 -e LLM_ENABLED=0 shelter-local-queue-candidate
if ($LASTEXITCODE) { throw 'CLIP demo startup failed' }
try {
    $Health=$null
    for ($i=0; $i -lt 90 -and !$Health; $i++) {
        try { $Health=Invoke-RestMethod http://127.0.0.1:8001/healthz -TimeoutSec 2 } catch { Start-Sleep -Seconds 1 }
    }
    if (!$Health) { throw 'CLIP demo not healthy' }
    $env:SHELTER_DB_PATH=$Analysis
    $env:SHELTER_TEST_OFFLINE_ANALYSIS='1'
    & $RunPy tests/clip_text_browse_e2e.py --constrained
    if ($LASTEXITCODE) { throw 'CLIP constrained requests failed' }
    docker exec shelter-clip-local cat /sys/fs/cgroup/memory.max /sys/fs/cgroup/memory.swap.max /sys/fs/cgroup/memory.peak /sys/fs/cgroup/memory.events
    docker inspect -f '{{.State.OOMKilled}}' shelter-clip-local
} finally {
    docker logs shelter-clip-local > "$Evidence/container-clip.log"
    docker stop shelter-clip-local
}
```

### 登入參考圖與 Render Free

固定基準 SHA 的既有 CI run `48470441448` 建立了 `playwright-evidence`。GitHub CLI 下載得 401，connector 雖取得檔案參考，本機仍無法下載 ZIP。使用受信任的原始 `frontend/e2e/reference/login-*.png` 時，保留原 Windows/Linux 匹配的瀏覽器及字型，執行現有 Playwright 配置的 `--grep login --update-snapshots=none`。Evidence 截圖可能是全視窗，應先核對是否確為 form 基準原檔。

```powershell
Push-Location frontend
try {
    foreach ($Width in 320,360,390,768,1024,1280,1440) {
        if (!(Test-Path -LiteralPath "e2e/reference/login-$Width.png" -PathType Leaf)) {
            throw "Missing trusted original login reference at $Width px"
        }
    }
    node node_modules/@playwright/test/cli.js test --grep login --update-snapshots=none
    if ($LASTEXITCODE) { throw 'Protected login comparison did not pass' }
} finally { Pop-Location }
```

Render Free Web Service 的本地檔案系統在閒置停止、重啟或重新部署時會丟失本機修改，Free 無法附加 persistent disk。SQLite 及任務佇列側車因此僅能在檔案實際保留的環境提供持久化。Free Postgres 有 30 日到期，Free Key Value 為記憶體資料，不符合此續驗的持久化要求。本次維持本地範圍。 [Render Free 官方文件](https://render.com/docs/free)

### 續驗結果與檔案

- 佇列與交易。新增 `backend/resource_worker_queue.py`、`tests/test_resource_worker_queue.py`。修改 `backend/resource_priority.py`、`backend/low_memory_runtime.py`、`backend/low_memory_worker.py`、`backend/main.py`、`backend/weekly_schedule.py`、`backend/resource_dispatch_ledger.py`、`tests/test_resource_admission.py`、`tests/test_resource_dispatch_ledger.py`、`tests/test_weekly_schedule.py` 及側車的 `.gitignore`。佇列 6 項、admission 7 項、priority 8 項與 solver bridge 8 項通過，ledger 10 項通過與 1 項 POSIX 權限斷言跳過。排程預覽和套用的 HTTP 測試證明一次計算、一次預覽行與一次業務套用。
- SQLite 跨平台。修改 `tests/test_adoption_snapshot.py` 的替換測試，快照 16 項全數通過。先前週間排程的檔案鎖與 fcntl 兩案例均單獨通過。
- CLIP 及舊模型隔離。新增 `backend/clip_asset_download.py`，修改 `backend/clip_release.py`、`backend/clip_translate.py`、`backend/requirements-low-memory.txt`、`backend/Dockerfile.low-memory`、`backend/Dockerfile.low-memory.dockerignore`、`backend/adoption_routes.py`、`backend/adoption_score_cache.py`、`tests/clip_text_browse_e2e.py`。Windows 的固定依賴與原生 HTTPS 建置驗證 240 張圖像索引。準備好的資料庫匯入已驗證的 80 筆領養分析，經真實 OPUS-MT 及 512 維 CLIP 文字 Worker，對 80 筆公開合成犬成功排序。Windows 主機上的圖像和文字併發提交只有一個原生程序同時執行，兩份向量均為 512 維。此主機測試沒有 Linux cgroup 限制。
- 登入畫面。在 `login-paired-no-reference/` 用固定 51c9020 基準及現行前端、同一瀏覽器與七種寬度各取 form，差異各為 0 px。補充比對沒有寫入 `frontend/e2e/reference`。受保護的原始 PNG 仍待取得，正式比對尚未完成。
- 記憶體與證據。512 MiB 前後的 baseline、peak、post 與 OOM 數據仍空白，Linux daemon pipe 權限拒絕。上述記錄位於 `frontend/.evidence/local-candidate/` 的 `queue-*.log`、`windows-clip-*.log` 與 `login-paired-no-reference.log`。同步更新 `CHECKPOINT.md`、`BLOCKERS.md`、`CARE_WORKFLOW_GUIDE.md`、`TEST_EVIDENCE.md` 和 `stages/DOCUMENT_SYNC.json`。既有領養成果與測試檔保留，完整工作樹變更用本節的 Git 指令列出。


## V8 歷史分析冷啟動（候選、尚未完整容器驗收）

- `backend/main.py` 在原資料庫初始化前呼叫既有 `scripts/start_offline_demo.py` 的安全準備函式，Docker 與直接 Uvicorn 的 Render 原生部署共用此入口。未設定 `SHELTER_OFFLINE_ANALYSIS_RELEASE` 時沿用原啟動方式；Docker CMD 直接啟動 Uvicorn，避免重複預檢。獨立 CLI wrapper 仍可手動使用，但非必要。候選尚需真實資產與完整應用程式驗收。
- 僅在隔離展示環境設定 `SHELTER_OFFLINE_ANALYSIS_RELEASE` 為經授權的 derived-only SQLite 檔案路徑；固定 SHA256 `1b77c51c8740c09f6560a2ec674b8640ab672fa1f037f7416c5104f28e00ecfa`。同時需要 `ADOPTION_ONLY_MODE=1`、`ADOPTION_SHOWCASE_ISOLATED_ACK=1`、`SHELTER_V8_DEMO_ENRICH=1`、獨立 `SHELTER_DB_PATH`、BIFOR 禁用；CLIP 啟用時使用已驗證索引 seed。此環境變數是候選程式介面，不是已修改的正式環境設定。
- 新資料庫先透過既有嚴格 prepare 工具核對並匯入原始分析，再執行 V8 enrichment，最後原子發布；不重新推論、不覆寫既有資料庫。已存在的展示資料庫僅做唯讀驗證：原始來源 80 隻動物各須有且僅有一筆符合固定模型 SHA、analyzed、無錯誤原因的歷史分析，再執行既有結構及 SHAP 檢查。分析表不存在、缺漏或多餘、模型或來源 ID 不符即明確停止，不自動重建。動物離所、重新入所及新增非來源動物不改變原始分析覆蓋率；實際可沿用性仍由現有身分與照護資格判斷。此檢查不等於對固定歷史 release 的逐值比對。
- 歷史 release 必須另行提供且核對 SHA；本次 Docker COPY 只包含必要四個 Python 腳本，未將任何新 SQLite 檔案或私人資料加入映像／Git。Render Free 的 ephemeral storage 仍不能保證業務資料持久化。冷重建只能恢復已驗證的展示 seed 和歷史分析，不會恢復後續使用者資料。完整容器與應用程式冷啟動、重啟、資料安全及 CI 仍待驗收。


### 歷史驗收與 CI-only fixture 分流

一般匯出／prepare／mixed 測試使用 `SHELTER_TEST_ANALYSIS_DB`、`SHELTER_TEST_RELEASE_DB` 指向該次隔離且已驗證的測試資料。固定歷史分析測試 `tests/test_historical_adoption.py` 和 `tests/test_historical_prepare.py` 使用獨立 `SHELTER_TEST_HISTORICAL_ANALYSIS_DB`（SHA256 `9b08ecd3581a62341aa19c69e444e6d6a5dc0b3e8df86fe4a2ebb240ee375984`）；後者另需 `SHELTER_TEST_HISTORICAL_RELEASE_DB`（SHA256 `1b77c51c8740c09f6560a2ec674b8640ab672fa1f037f7416c5104f28e00ecfa`）。不能以本次生成的 CI 資料代替固定原始資料。完整 checkout 與授權 fixture 就緒後，明確設定上述歷史變數並分別執行 `python -m unittest discover -s tests -p test_historical_adoption.py -v`（9 項：5 項固定歷史資產與 4 項獨立名冊政策邊界）、`python -m unittest discover -s tests -p test_historical_prepare.py -v`（4 項），確認沒有跳過。未提供原始資產的 skipped 並非歷史驗收通過。


## 2026-12-11 — 暫時展示（本機，不變更正式環境）

本次展示只要求既有頁面能正常載入及讀取歷史分析，不要求重新預測或原生搜尋的效能驗收。使用已核對的 derived-only release，不再執行上方離線訓練/預測步驟。先在目前分支的完整 checkout 使用已安裝 backend/requirements.txt 與 frontend/node_modules 的環境：

```powershell
python scripts/start_temporary_demo.py "C:\path\shelter-offline-analysis-release.sqlite3"
# 第二個終端機（同一 checkout）
$env:VITE_API_URL=''
$env:VITE_SHELTER_DEMO='false'
npm.cmd --prefix frontend run dev
```

後端監聽 127.0.0.1:8001，前端 127.0.0.1:8000。每次啟動建立新的私有暫存目錄，印出 DB 路徑；原始資料、已有 DB 及正式環境不被此 launcher 修改。只在此子程序暫停 CLIP、BIFOR、LLM 及 low-memory 模式，不移除功能或依賴。前端既有 offline_browse 路徑保留目錄、照護篩選、歷史分數和 SHAP 詳情；外觀文字搜尋不顯示，不冒充 CLIP 推論。OR-Tools 既有排程保留，實際運作待測。不得使用既有 production credentials 或對外公開此本機展示。若有需要保留使用者操作資料，將該次獨立 DB 保存在使用者指定的私有位置，而非提交 Git。

本機驗收：/healthz 回傳 ok，登入管理者，打開 /adoption、點選實際 /adoption/:id 詳情、確認舊分數/SHAP、照片、照護篩選、翻頁、儀表板與資源頁面；至少檢查一個桌面與一個手機寬度，不更新受保護的正式參考圖。該 launcher 的隔離環境建構與真實 release SHA 已檢查；完整啟動與瀏覽器仍須執行，不得當作通過。展示驗收不取代 N2/N3/NF、正式 CI 或 production gate。


## 2026-12-11 — 暫時展示的原生功能恢復與最後 Gemini 啟用

使用 Linux/WSL2 的完整 checkout（native CLIP/OPUS-MT 既有 supervisor 要求 Linux memory cgroup 與 flock）。只要求基本功能，不宣稱 512 MiB/0.1 CPU、正式研究或正式部署驗收。原始 release 沿用已提供的固定 SHA，不重新執行 XGBoost/SHAP。

1. 在既有 venv 安裝缺少的鎖定依賴：python -m pip install -r backend/requirements.txt -r backend/requirements-low-memory.txt。前端使用既有 npm ci。不要重裝已可用依賴。
2. 先重用先前 Windows 建置的完整 verified CLIP/OPUS-MT assets 目錄（包含 240 張索引、原始 pinned vision/text/translation、manifest），若未保留才在可正常存取 Hugging Face 的授權主機執行 python backend/clip_release.py --build --assets "$ASSETS"。既有 build 對已存在目錄只 verify；禁止修改 hash、假索引或未驗證替代模型。
3. 設 RELEASE 與 ASSETS 為本機已核對的實際路徑，執行 python scripts/start_temporary_demo.py "$RELEASE" --clip-assets "$ASSETS"。launcher 先跑原有 native CP-SAT parent/child smoke，再檢查 native dependencies、完整 CLIP/OPUS-MT release 與 cgroup 餘裕；不自行下載模型、不呼叫 Gemini。新建隔離 DB，LLM_DISABLED。預設直接 OR-Tools CP-SAT（SHELTER_SOLVER_WORKER_ENABLED=0），CLIP/OPUS-MT 仍用原 supervisor，local-only soft memory cap 2048 MiB（實際有效上限受 cgroup 限制）。不設定虛構 solver reserve；如已有同環境量測，才加 --solver-reserve-mib N。不要同時做大量排程和外觀查詢。
4. 前端 VITE_API_URL='' VITE_SHELTER_DEMO=false npm --prefix frontend run dev。實際登入本機 manager，檢查健康、80 筆歷史資料目錄、SHAP、照護、資源配置預覽（solver_status OPTIMAL/FEASIBLE，勿套用正式資料）、英文外觀查詢 a brown dog、繁中查詢 棕色長毛狗（translation_model_version=opus-mt，search_mode=clip_text，visual_score 有限值且在 [-1,1]），確認圖片與篩選；以桌面及手機寬度截圖。歷史 stale 合法，不能因舊 E2E 要求 analyzed 而重算或降低正式測試。
5. 上述真實 smoke 完成，停止本機 server。獨立查核原 Gemini 專案仍為免費方案、剩餘額度及共用台帳；保留既有 model/key，使用現有安全環境注入（不輸出 key）。僅展示資料獲准時 LLM_DATA_APPROVED=1。以同一個已建立且保留 SQLite ledger 的 workspace 恢復：python scripts/start_temporary_demo.py "$RELEASE" --clip-assets "$ASSETS" --resume-workspace "$WORKSPACE" --enable-llm --free-tier-verified。此 flag 代表執行者已獨立驗證 free tier，不是程式自動查帳。若不能確認則不使用 flag、不發真實請求。既有 settings_error 先檢查模型/key/資料/本地預算；使用 /api/llm/usage 與一次獲准的合成資料真實請求檢查 connected，不以 mock 或 unverified 表示已連線，不換模型/專案/金鑰、不重複請求。保持 USD 0。
6. 此輪未在可用完整 checkout 與真實 native 模型資產的環境執行第 1–5 步；本地測試僅證明 launcher configuration boundary。不要聲稱已啟用正在運行的模型或 Gemini。正式 main、部署環境、CI/研究門檻皆不變。


### Cloud loopback 埠

若預設的 8000/8001 已被環境占用，選擇兩個空閒埠。以下使用 14174 與 18101，遵守同一份隔離資料與既有資產驗證。

```bash
SHELTER_CORS_ORIGINS=http://127.0.0.1:14174 python scripts/start_temporary_demo.py "$RELEASE" --clip-assets "$ASSETS" --port 18101
VITE_API_URL=http://127.0.0.1:18101 VITE_SHELTER_DEMO=false npm --prefix frontend run dev -- --port 14174
```

恢復同一展示工作區時帶上相同的 API 埠與 CORS 設定。

用側欄或手機選單進入「健康行政核對」。現行 Vite 開發 proxy 同時使用 /health，直接重新整理該頁會到達 proxy。


## 2026-12-11 — bundled temporary V8 release

For the public synthetic demo only, fresh isolated V8 startup uses the compact historical numerical asset in backend/adoption_assets/historical_v8_scores.b64. No actual XGBoost/SHAP inference, original roster DB, accounts or images are shipped in that asset. Reconstruct using verified original seed (or pinned CLIP indexed seed); validate complete row digest and strict source identity before V8 enrichment, then publish atomically. Explicit SHELTER_OFFLINE_ANALYSIS_RELEASE continues to use fixed SQLite SHA. Existing destination is never overwritten/reseeded. Render native build retains original pinned CLIP/OPUS-MT build command. Use existing approved isolated flags and independent demo DB. Owner allows current demonstration main push without new formal acceptance; this is not evidence of current hosted operation. No paid changes or new Gemini request without confirmed free-tier budget.
