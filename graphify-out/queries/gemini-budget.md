# gemini-budget

Source SHA: `29ef33ee84fae08412fb84cf78888db6e48aebe9`

Matched 73 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- care_dialogue.py — `backend/care_dialogue.py:L1`
- care_dialogue_cases.py — `backend/care_dialogue_cases.py:L1`
- chat_telemetry.py — `backend/chat_telemetry.py:L1`
- llm_service.py — `backend/llm_service.py:L1`
- gemini_call() — `backend/llm_service.py:L144`
- Shared Gemini transport, local quota ledger and summary cache. — `backend/llm_service.py:L1`
- research_gemini_budget.py — `tests/research_gemini_budget.py:L1`
- test_research_gemini_budget.py — `tests/test_research_gemini_budget.py:L1`
- GeminiBudgetTests — `tests/test_research_gemini_budget.py:L12`
- Role-scoped shelter queries and optional Gemini synthesis. — `backend/shelter_chat.py:L1`
- CHATBOT_TEST_GEMINI_API_KEY — `.github/workflows/chat-agent-regression.yml:L66`
- run_real_gemini — `.github/workflows/chat-agent-regression.yml:L22`
- real-gemini — `.github/workflows/chat-agent-regression.yml:L34`
- GEMINI_API_KEY — `.github/workflows/chatbot-isolated-browser.yml:L21`
- GEMINI_API_KEY — `.github/workflows/chatbot-natural-language-candidate.yml:L26`
- GEMINI_API_KEY — `.github/workflows/chatbot-research-validation.yml:L91`
- GEMINI_API_KEY — `.github/workflows/chatbot-semantic-pilot.yml:L54`
- GEMINI_API_KEY — `.github/workflows/n3-ux.yml:L18`
- Run the frozen workflow matrix with a simulated, abstaining Gemini transport. — `tests/run_mock_chatbot_experiment.py:L1`
- Guarded real-Gemini experiment. Ordinary PR checks never run this entrypoint. — `tests/run_real_chatbot_experiment.py:L1`
- SQLite persistence and mocked Gemini coverage. No test calls the external API. — `tests/test_care_summary.py:L1`
- .test_chat_mocked_gemini_is_deidentified_and_degrades() — `tests/test_weekly_schedule.py:L736`
- Held-out authored conversations; not imported by runtime intent recognition.… — `backend/care_dialogue_cases.py:L1`
- choices() — `backend/care_dialogue.py:L45`
- matching_labels() — `backend/care_dialogue.py:L37`
- model_choice() — `backend/care_dialogue.py:L83`
- next_text() — `backend/care_dialogue.py:L92`
- Local-first care intent routing. The model may classify, never select a task or… — `backend/care_dialogue.py:L1`
- Return all plausible (task label, outcome) pairs; never choose by list order. — `backend/care_dialogue.py:L46`
- SemanticClassification — `backend/care_dialogue.py:L63`
- validate_classification() — `backend/care_dialogue.py:L69`
- measured() — `backend/chat_telemetry.py:L19`
- call() — `backend/chat_telemetry.py:L21`
- observation() — `backend/chat_telemetry.py:L9`
- Request-local semantic usage, shared by Agent and read-only chat. — `backend/chat_telemetry.py:L1`

## Edges
- care_dialogue.py → choices() (contains; EXTRACTED)
- care_dialogue.py → matching_labels() (contains; EXTRACTED)
- care_dialogue.py → model_choice() (contains; EXTRACTED)
- care_dialogue.py → next_text() (contains; EXTRACTED)
- care_dialogue.py → SemanticClassification (contains; EXTRACTED)
- care_dialogue.py → validate_classification() (contains; EXTRACTED)
- Held-out authored conversations; not imported by runtime intent recognition.… → care_dialogue_cases.py (rationale_for; EXTRACTED)
- model_choice() → validate_classification() (calls; EXTRACTED)
- Local-first care intent routing. The model may classify, never select a task or… → care_dialogue.py (rationale_for; EXTRACTED)
- Return all plausible (task label, outcome) pairs; never choose by list order. → choices() (rationale_for; EXTRACTED)
- chat_telemetry.py → measured() (contains; EXTRACTED)
- chat_telemetry.py → observation() (contains; EXTRACTED)
- measured() → call() (indirect_call; INFERRED)
- Request-local semantic usage, shared by Agent and read-only chat. → chat_telemetry.py (rationale_for; EXTRACTED)
- llm_service.py → observation() (imports; EXTRACTED)
- llm_service.py → gemini_call() (contains; EXTRACTED)
- Shared Gemini transport, local quota ledger and summary cache. → llm_service.py (rationale_for; EXTRACTED)
- test_research_gemini_budget.py → research_gemini_budget.py (imports_from; EXTRACTED)
- test_research_gemini_budget.py → GeminiBudgetTests (contains; EXTRACTED)
- ai_tools.py → llm_service.py (imports; EXTRACTED)
- care_dialogue.py → care_workflow.py (imports; EXTRACTED)
- care_dialogue.py → agent_mode() (imports; EXTRACTED)
- care_dialogue.py → generate_tool() (imports; EXTRACTED)
- care_dialogue.py → pydantic (imports_from; EXTRACTED)
- care_dialogue.py → re (imports; EXTRACTED)
- care_dialogue.py → typing (imports_from; EXTRACTED)
- choices() → display_label() (calls; EXTRACTED)
- choices() → result_code() (calls; EXTRACTED)
- choices() → re (calls; EXTRACTED)
- matching_labels() → display_label() (calls; EXTRACTED)
- matching_labels() → re (calls; EXTRACTED)
- model_choice() → display_label() (calls; EXTRACTED)
- model_choice() → result_title() (calls; EXTRACTED)
- model_choice() → agent_mode() (calls; EXTRACTED)
- model_choice() → generate_tool() (calls; EXTRACTED)
- next_text() → display_label() (calls; EXTRACTED)
- next_text() → next_task() (calls; EXTRACTED)
- next_text() → result_title() (calls; EXTRACTED)
- SemanticClassification → BaseModel (inherits; EXTRACTED)
- care_summary.py → llm_service.py (imports; EXTRACTED)
