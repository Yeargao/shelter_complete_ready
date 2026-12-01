# frontend-backend-api

Source SHA: `bde1b382aa460c8754d93e41d299446dfb3c0277`

Matched 89 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- HTTP routes mounted inside the existing authenticated schedule router. The… — `backend/recovery_routes.py:L1`
- Fetch 162 distinct Austin Animal Center intakes from 2026-10-23 onward. Run… — `backend/tools/import_austin_162.py:L1`
- react-router-dom@^6.28.0 — `frontend/package.json:L15`
- fetch-depth — `.github/workflows/chat-agent-regression.yml:L43`
- fetch-depth — `.github/workflows/deployment-gate.yml:L29`
- fetch-depth — `.github/workflows/document-consistency.yml:L33`
- fetch-depth — `.github/workflows/graphify-index.yml:L36`
- react-router-dom — `frontend/package.json:L15`
- validate_endpoints() — `tests/generate_runtime_contract.py:L28`
- Bounded semantic-router pilot, NOT full-agent or independent-test-set… — `tests/run_chatbot_semantic_pilot.py:L1`
- .test_shared_router_covers_all_operation_types() — `tests/test_chat_report_drafts.py:L750`
- .test_literal_endpoint() — `tests/test_document_sync.py:L121`
- Exercise the actual mounted request/notification HTTP endpoints against SQLite.… — `tests/test_recovery_routes.py:L1`
- main.py — `backend/main.py:L1`
- add_staff() — `backend/main.py:L373`
- allocate() — `backend/main.py:L713`
- analyze_animal_photo() — `backend/main.py:L1002`
- animal() — `backend/main.py:L270`
- animal_deworming() — `backend/main.py:L425`
- animal_stays() — `backend/main.py:L245`
- animal_vaccinations() — `backend/main.py:L419`
- AnimalExitInput — `backend/main.py:L200`
- AnimalInput — `backend/main.py:L187`
- AnimalReadmitInput — `backend/main.py:L204`
- animals() — `backend/main.py:L235`
- auth_guard() — `backend/main.py:L67`
- batch_reassign() — `backend/main.py:L989`
- BatchRequest — `backend/main.py:L984`
- build_tasks() — `backend/main.py:L610`
- change_task() — `backend/main.py:L455`
- connect() — `backend/main.py:L104`
- create_animal() — `backend/main.py:L272`
- create_profile() — `backend/main.py:L327`
- delete_profile() — `backend/main.py:L340`
- edit_staff() — `backend/main.py:L381`

## Edges
- main.py → add_staff() (contains; EXTRACTED)
- main.py → allocate() (contains; EXTRACTED)
- main.py → analyze_animal_photo() (contains; EXTRACTED)
- main.py → animal() (contains; EXTRACTED)
- main.py → animal_deworming() (contains; EXTRACTED)
- main.py → animal_stays() (contains; EXTRACTED)
- main.py → animal_vaccinations() (contains; EXTRACTED)
- main.py → AnimalExitInput (contains; EXTRACTED)
- main.py → AnimalInput (contains; EXTRACTED)
- main.py → AnimalReadmitInput (contains; EXTRACTED)
- main.py → animals() (contains; EXTRACTED)
- main.py → auth_guard() (contains; EXTRACTED)
- main.py → batch_reassign() (contains; EXTRACTED)
- main.py → BatchRequest (contains; EXTRACTED)
- main.py → build_tasks() (contains; EXTRACTED)
- main.py → change_task() (contains; EXTRACTED)
- main.py → connect() (contains; EXTRACTED)
- main.py → create_animal() (contains; EXTRACTED)
- main.py → create_profile() (contains; EXTRACTED)
- main.py → delete_profile() (contains; EXTRACTED)
- main.py → edit_staff() (contains; EXTRACTED)
- add_staff() → connect() (calls; EXTRACTED)
- analyze_animal_photo() → connect() (indirect_call; INFERRED)
- animal_deworming() → connect() (calls; EXTRACTED)
- animal_stays() → connect() (calls; EXTRACTED)
- animal_vaccinations() → connect() (calls; EXTRACTED)
- animals() → connect() (calls; EXTRACTED)
- batch_reassign() → BatchRequest (references; EXTRACTED)
- batch_reassign() → connect() (calls; EXTRACTED)
- build_tasks() → connect() (calls; EXTRACTED)
- change_task() → connect() (calls; EXTRACTED)
- create_animal() → AnimalInput (references; EXTRACTED)
- create_animal() → connect() (calls; EXTRACTED)
- create_profile() → connect() (calls; EXTRACTED)
- delete_profile() → connect() (calls; EXTRACTED)
- edit_staff() → connect() (calls; EXTRACTED)
- react-router-dom@^6.28.0 → react-router-dom (declares; EXTRACTED)
- main.py → ai_tools.py (imports_from; EXTRACTED)
- main.py → mount() (imports; EXTRACTED)
- main.py → care_workflow.py (imports_from; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/services/api.ts — L6, L98, L126 (3 matches)
- backend/ai_tools.py — L146, L158 (2 matches)
- backend/chat_agent.py — L308, L316, L1208, L1233 (7 matches)
- backend/main.py — L58, L231, L234, L238 (44 matches)
- backend/recovery_routes.py — L27, L36, L43, L49 (24 matches)
- backend/shelter_chat.py — L245, L481 (2 matches)
- backend/smart_tools.py — L184, L191, L278, L300 (14 matches)
- backend/weekly_schedule.py — L611, L641, L664, L731 (19 matches)
- frontend/src/App.tsx — L60, L84 (2 matches)
- frontend/src/components/animals/AnimalForm.tsx — L70 (1 matches)
- frontend/src/components/common/AmendmentPhotos.tsx — L5 (1 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L8, L14, L16 (3 matches)
- frontend/src/components/common/ShelterChat.tsx — L30 (1 matches)
- frontend/src/components/common/SmartPanels.tsx — L56, L86, L119 (3 matches)
- frontend/src/components/common/TaskPhotos.tsx — L10 (1 matches)
- frontend/src/components/common/smartState.ts — L19 (1 matches)
- frontend/src/pages/AgentEvaluation.tsx — L44 (1 matches)
- frontend/src/pages/AnimalCreate.tsx — L2 (1 matches)
