# gemini-budget

Source SHA: `ba6483748fe734a34676ddd23afebfca6a1a9606`

Matched 101 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- care_dialogue.py — `backend/care_dialogue.py:L1`
- care_dialogue_cases.py — `backend/care_dialogue_cases.py:L1`
- chat_telemetry.py — `backend/chat_telemetry.py:L1`
- llm_service.py — `backend/llm_service.py:L1`
- gemini_call() — `backend/llm_service.py:L158`
- GeminiTransportDisabled — `backend/llm_service.py:L154`
- Shared Gemini transport, local quota ledger and summary cache. — `backend/llm_service.py:L1`
- research_gemini_budget.py — `tests/research_gemini_budget.py:L1`
- test_research_gemini_budget.py — `tests/test_research_gemini_budget.py:L1`
- GeminiBudgetTests — `tests/test_research_gemini_budget.py:L20`
- Role-scoped shelter queries and optional Gemini synthesis. — `backend/shelter_chat.py:L1`
- GEMINI_API_KEY — `.github/workflows/adoption-research.yml:L118`
- GEMINI_API_KEY — `.github/workflows/amendment-contract-acceptance.yml:L25`
- GEMINI_API_KEY — `.github/workflows/bifor-contract.yml:L95`
- GEMINI_API_KEY — `.github/workflows/bifor-source-acquisition.yml:L180`
- CHATBOT_TEST_GEMINI_API_KEY — `.github/workflows/chat-agent-regression.yml:L58`
- run_real_gemini — `.github/workflows/chat-agent-regression.yml:L14`
- real-gemini — `.github/workflows/chat-agent-regression.yml:L26`
- GEMINI_API_KEY — `.github/workflows/chatbot-isolated-browser.yml:L23`
- GEMINI_API_KEY — `.github/workflows/chatbot-natural-language-candidate.yml:L24`
- GEMINI_API_KEY — `.github/workflows/chatbot-research-validation.yml:L93`
- GEMINI_API_KEY — `.github/workflows/chatbot-semantic-pilot.yml:L68`
- GEMINI_API_KEY — `.github/workflows/historical-retired-model-replay.yml:L12`
- GEMINI_API_KEY — `.github/workflows/n3-ux.yml:L20`
- CHATBOT_TEST_GEMINI_API_KEY — `.github/workflows/resource-admission-integration.yml:L23`
- GEMINI_API_KEY — `.github/workflows/resource-admission-integration.yml:L22`
- GEMINI_API_KEY — `.github/workflows/resource-browser-native-acceptance.yml:L22`
- GEMINI_API_KEY — `.github/workflows/resource-targeted-performance.yml:L18`
- Run the frozen workflow matrix with a simulated, abstaining Gemini transport. — `tests/run_mock_chatbot_experiment.py:L1`
- Guarded real-Gemini experiment. Ordinary PR checks never run this entrypoint. — `tests/run_real_chatbot_experiment.py:L1`
- SQLite persistence and mocked Gemini coverage. No test calls the external API. — `tests/test_care_summary.py:L1`
- .test_chat_mocked_gemini_is_deidentified_and_degrades() — `tests/test_weekly_schedule.py:L5476`
- asserted_execution() — `backend/care_dialogue.py:L121`
- Held-out authored conversations; not imported by runtime intent recognition.… — `backend/care_dialogue_cases.py:L1`
- choices() — `backend/care_dialogue.py:L45`

## Edges
- care_dialogue.py → asserted_execution() (contains; EXTRACTED)
- care_dialogue.py → choices() (contains; EXTRACTED)
- Held-out authored conversations; not imported by runtime intent recognition.… → care_dialogue_cases.py (rationale_for; EXTRACTED)
- llm_service.py → gemini_call() (indirect_call; INFERRED)
- llm_service.py → GeminiTransportDisabled (contains; EXTRACTED)
- gemini_call() → GeminiTransportDisabled (calls; EXTRACTED)
- Shared Gemini transport, local quota ledger and summary cache. → llm_service.py (rationale_for; EXTRACTED)
- test_research_gemini_budget.py → research_gemini_budget.py (imports_from; EXTRACTED)
- test_research_gemini_budget.py → GeminiBudgetTests (contains; EXTRACTED)
- ai_tools.py → llm_service.py (imports; EXTRACTED)
- care_dialogue.py → injury_observation() (contains; EXTRACTED)
- care_dialogue.py → matching_labels() (contains; EXTRACTED)
- care_dialogue.py → model_choice() (contains; EXTRACTED)
- care_dialogue.py → next_text() (contains; EXTRACTED)
- care_dialogue.py → SemanticClassification (contains; EXTRACTED)
- care_dialogue.py → validate_classification() (contains; EXTRACTED)
- care_dialogue.py → care_workflow.py (imports; EXTRACTED)
- care_dialogue.py → agent_mode() (imports; EXTRACTED)
- care_dialogue.py → generate_tool() (imports; EXTRACTED)
- care_dialogue.py → pydantic (imports_from; EXTRACTED)
- care_dialogue.py → re (imports; EXTRACTED)
- care_dialogue.py → typing (imports_from; EXTRACTED)
- asserted_execution() → re (calls; EXTRACTED)
- choices() → display_label() (calls; EXTRACTED)
- choices() → result_code() (calls; EXTRACTED)
- choices() → re (calls; EXTRACTED)
- Local-first care intent routing. The model may classify, never select a task or… → care_dialogue.py (rationale_for; EXTRACTED)
- Return all plausible (task label, outcome) pairs; never choose by list order. → choices() (rationale_for; EXTRACTED)
- care_summary.py → llm_service.py (imports; EXTRACTED)
- chat_agent.py → care_dialogue.py (imports; EXTRACTED)
- chat_agent.py → chat_telemetry.py (imports; EXTRACTED)
- chat() → asserted_execution() (calls; EXTRACTED)
- chat() → choices() (calls; EXTRACTED)
- chat_telemetry.py → decision_endpoint() (contains; EXTRACTED)
- chat_telemetry.py → decision_trace() (contains; EXTRACTED)
- chat_telemetry.py → measured() (contains; EXTRACTED)
- chat_telemetry.py → observation() (contains; EXTRACTED)
- chat_telemetry.py → receipt_ref() (contains; EXTRACTED)
- chat_telemetry.py → contextvars (imports_from; EXTRACTED)
- chat_telemetry.py → functools (imports_from; EXTRACTED)
