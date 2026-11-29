# Semantic routing pilot (not release acceptance)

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
