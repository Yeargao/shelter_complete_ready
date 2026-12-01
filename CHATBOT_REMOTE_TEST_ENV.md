# Chatbot isolated GitHub Actions development environment

> **歷史版本／研究紀錄（非現行操作規格）**：保留本文件原始時點、命令與結果供稽核。現行功能、安裝方式、權限、異常回報、部署政策及驗收狀態請以 [README.md](README.md)、[CHECKPOINT.md](CHECKPOINT.md) 與其指向的權威來源為準。不可依本文的舊收回、重置或模型部署指令操作正式資料。

Development and test commits stay on the draft PR branch. Existing regression
workflows remain unchanged. The new browser job runs on an ephemeral Ubuntu
runner, initializes a fresh synthetic SQLite database using production migrations,
starts FastAPI and Vite on loopback, disables Gemini, and checks browser actions
against the database. No deployment commands or production credentials are used.

The browser acceptance is a smoke test, not the complete 189-family acceptance.
Real Gemini, baseline-vs-hybrid evaluation, full browser workflows and visual
comparison still need implementation and execution. A successful smoke job does
not authorize merging. Keep PR #4 draft until all release requirements pass.

GitHub Actions may coexist with separately configured Vercel/Render preview
integrations; this workflow itself never deploys or contacts those services.
