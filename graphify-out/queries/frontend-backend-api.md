# frontend-backend-api

Source SHA: `433265acb4ca6c6f56be6eef44127845f7214090`

Matched 115 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- Fetch 162 distinct Austin Animal Center intakes from 2026-10-23 onward. Run… — `backend/tools/import_austin_162.py:L1`
- react-router-dom@^6.28.0 — `frontend/package.json:L15`
- fetch-depth — `.github/workflows/chat-agent-regression.yml:L46`
- fetch-depth — `.github/workflows/deployment-gate.yml:L38`
- fetch-depth — `.github/workflows/document-consistency.yml:L17`
- fetch-depth — `.github/workflows/graphify-index.yml:L36`
- react-router-dom — `frontend/package.json:L15`
- validate_endpoints() — `tests/generate_runtime_contract.py:L28`
- Bounded semantic-router pilot, NOT full-agent or independent-test-set… — `tests/run_chatbot_semantic_pilot.py:L1`
- .test_shared_router_covers_all_operation_types() — `tests/test_chat_report_drafts.py:L585`
- .test_literal_endpoint() — `tests/test_document_sync.py:L121`
- main.py — `backend/main.py:L1`
- add_staff() — `backend/main.py:L515`
- adoption() — `backend/main.py:L378`
- allocate() — `backend/main.py:L853`
- analyze_animal_photo() — `backend/main.py:L1239`
- animal() — `backend/main.py:L308`
- animal_deworming() — `backend/main.py:L567`
- animal_needs() — `backend/main.py:L426`
- animal_stays() — `backend/main.py:L283`
- animal_vaccinations() — `backend/main.py:L561`
- AnimalExitInput — `backend/main.py:L238`
- AnimalInput — `backend/main.py:L225`
- AnimalReadmitInput — `backend/main.py:L242`
- animals() — `backend/main.py:L273`
- assess() — `backend/main.py:L360`
- auth_guard() — `backend/main.py:L68`
- batch_health() — `backend/main.py:L373`
- batch_reassign() — `backend/main.py:L1171`
- BatchRequest — `backend/main.py:L1166`
- build_tasks() — `backend/main.py:L750`
- change_task() — `backend/main.py:L597`
- connect() — `backend/main.py:L103`
- create_animal() — `backend/main.py:L310`
- create_profile() — `backend/main.py:L469`

## Edges
- main.py → add_staff() (contains; EXTRACTED)
- main.py → adoption() (contains; EXTRACTED)
- main.py → allocate() (contains; EXTRACTED)
- main.py → analyze_animal_photo() (contains; EXTRACTED)
- main.py → animal() (contains; EXTRACTED)
- main.py → animal_deworming() (contains; EXTRACTED)
- main.py → animal_needs() (contains; EXTRACTED)
- main.py → animal_stays() (contains; EXTRACTED)
- main.py → animal_vaccinations() (contains; EXTRACTED)
- main.py → AnimalExitInput (contains; EXTRACTED)
- main.py → AnimalInput (contains; EXTRACTED)
- main.py → AnimalReadmitInput (contains; EXTRACTED)
- main.py → animals() (contains; EXTRACTED)
- main.py → assess() (contains; EXTRACTED)
- main.py → auth_guard() (contains; EXTRACTED)
- main.py → batch_health() (contains; EXTRACTED)
- main.py → batch_reassign() (contains; EXTRACTED)
- main.py → BatchRequest (contains; EXTRACTED)
- main.py → build_tasks() (contains; EXTRACTED)
- main.py → change_task() (contains; EXTRACTED)
- main.py → connect() (contains; EXTRACTED)
- main.py → create_animal() (contains; EXTRACTED)
- main.py → create_profile() (contains; EXTRACTED)
- add_staff() → connect() (calls; EXTRACTED)
- analyze_animal_photo() → connect() (indirect_call; INFERRED)
- animal_deworming() → connect() (calls; EXTRACTED)
- animal_needs() → connect() (calls; EXTRACTED)
- animal_stays() → connect() (calls; EXTRACTED)
- animal_vaccinations() → connect() (calls; EXTRACTED)
- animals() → connect() (calls; EXTRACTED)
- batch_health() → assess() (calls; EXTRACTED)
- batch_health() → connect() (calls; EXTRACTED)
- batch_reassign() → BatchRequest (references; EXTRACTED)
- batch_reassign() → connect() (calls; EXTRACTED)
- build_tasks() → connect() (calls; EXTRACTED)
- change_task() → connect() (calls; EXTRACTED)
- create_animal() → AnimalInput (references; EXTRACTED)
- create_animal() → connect() (calls; EXTRACTED)
- create_profile() → connect() (calls; EXTRACTED)
- react-router-dom@^6.28.0 → react-router-dom (declares; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/services/api.ts — L6, L96 (2 matches)
- backend/ai_tools.py — L146, L158 (2 matches)
- backend/chat_agent.py — L308, L1082, L1107, L1141 (6 matches)
- backend/main.py — L59, L269, L272, L276 (44 matches)
- backend/shelter_chat.py — L245, L481 (2 matches)
- backend/smart_tools.py — L184, L191, L278, L300 (14 matches)
- backend/weekly_schedule.py — L609, L639, L662, L730 (19 matches)
- frontend/src/App.tsx — L59, L83 (2 matches)
- frontend/src/components/animals/AnimalForm.tsx — L70 (1 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L8, L14, L16 (3 matches)
- frontend/src/components/common/ShelterChat.tsx — L30 (1 matches)
- frontend/src/components/common/SmartPanels.tsx — L56, L86, L119 (3 matches)
- frontend/src/components/common/TaskPhotos.tsx — L10 (1 matches)
- frontend/src/components/common/smartState.ts — L19 (1 matches)
- frontend/src/pages/AgentEvaluation.tsx — L13 (1 matches)
- frontend/src/pages/AnimalCreate.tsx — L2 (1 matches)
- frontend/src/pages/AnimalDetail.tsx — L18, L21 (2 matches)
- frontend/src/pages/AnimalList.tsx — L10 (1 matches)
