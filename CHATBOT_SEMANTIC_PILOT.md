# Semantic routing pilot (not release acceptance)

> **歷史版本／研究紀錄（非現行操作規格）**：保留本文件原始時點、命令與結果供稽核。現行功能、安裝方式、權限、異常回報、部署政策及驗收狀態請以 [README.md](README.md)、[CHECKPOINT.md](CHECKPOINT.md) 與其指向的權威來源為準。不可依本文的舊收回、重置或模型部署指令操作正式資料。

The 8 authored synthetic utterances exercise the existing care outcome classifier
with identical valid task/outcome candidates in rule-based, LLM-first and hybrid
ordering. This is a preliminary classifier experiment only, not a complete
agent comparison, not the 189 scenario families, and not an untouched holdout.
No task-success or cost claim follows from it. Cases requiring real Gemini are
marked unmeasured if a dedicated CHATBOT_TEST_GEMINI_API_KEY is absent.
The Actions job has no deployment steps, only synthetic input and an ephemeral
SQLite quota ledger. Each model-enabled mode makes at most 8 calls, no automatic
retries; the total maximum is 16 calls for this pilot. Actual token fields are
separate from pre-call estimates. The existing operational regression workflows
continue to run with Gemini disabled.
