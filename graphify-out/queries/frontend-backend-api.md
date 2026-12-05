# frontend-backend-api

Source SHA: `f2e56d1ecc0718848e8b040456aeaeb9e39fdec2`

Matched 104 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- decision_endpoint() — `backend/chat_telemetry.py:L39`
- HTTP routes mounted inside the existing authenticated schedule router. The… — `backend/recovery_routes.py:L1`
- Fetch 162 distinct Austin Animal Center intakes from 2026-10-23 onward. Run… — `backend/tools/import_austin_162.py:L1`
- react-router-dom@^6.28.0 — `frontend/package.json:L15`
- fetch-depth — `.github/workflows/chat-agent-regression.yml:L38`
- fetch-depth — `.github/workflows/deployment-gate.yml:L29`
- fetch-depth — `.github/workflows/document-consistency.yml:L33`
- fetch-depth — `.github/workflows/graphify-index.yml:L31`
- react-router-dom — `frontend/package.json:L15`
- validate_endpoints() — `tests/generate_runtime_contract.py:L28`
- Bounded semantic-router pilot, NOT full-agent or independent-test-set… — `tests/run_chatbot_semantic_pilot.py:L1`
- .test_shared_router_covers_all_operation_types() — `tests/test_chat_report_drafts.py:L1535`
- .test_literal_endpoint() — `tests/test_document_sync.py:L763`
- Exercise the actual mounted request/notification HTTP endpoints against SQLite.… — `tests/test_recovery_routes.py:L1`
- main.py — `backend/main.py:L1`
- add_staff() — `backend/main.py:L463`
- adoption_source_ids() — `backend/main.py:L222`
- allocate() — `backend/main.py:L836`
- analyze_animal_photo() — `backend/main.py:L1127`
- animal() — `backend/main.py:L361`
- animal_deworming() — `backend/main.py:L540`
- animal_display_row() — `backend/main.py:L230`
- animal_stays() — `backend/main.py:L269`
- animal_vaccinations() — `backend/main.py:L534`
- AnimalExitInput — `backend/main.py:L200`
- AnimalInput — `backend/main.py:L187`
- AnimalReadmitInput — `backend/main.py:L205`
- animals() — `backend/main.py:L256`
- auth_guard() — `backend/main.py:L67`
- batch_reassign() — `backend/main.py:L1114`
- BatchRequest — `backend/main.py:L1109`
- build_tasks() — `backend/main.py:L725`
- change_task() — `backend/main.py:L570`
- check_stay_preview() — `backend/main.py:L292`
- connect() — `backend/main.py:L104`

## Edges
- main.py → add_staff() (contains; EXTRACTED)
- main.py → adoption_source_ids() (contains; EXTRACTED)
- main.py → allocate() (contains; EXTRACTED)
- main.py → analyze_animal_photo() (contains; EXTRACTED)
- main.py → animal() (contains; EXTRACTED)
- main.py → animal_deworming() (contains; EXTRACTED)
- main.py → animal_display_row() (contains; EXTRACTED)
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
- main.py → check_stay_preview() (contains; EXTRACTED)
- main.py → connect() (indirect_call; INFERRED)
- add_staff() → connect() (calls; EXTRACTED)
- analyze_animal_photo() → connect() (indirect_call; INFERRED)
- animal_deworming() → connect() (calls; EXTRACTED)
- animal_stays() → connect() (calls; EXTRACTED)
- animal_vaccinations() → connect() (calls; EXTRACTED)
- animals() → adoption_source_ids() (calls; EXTRACTED)
- animals() → animal_display_row() (calls; EXTRACTED)
- animals() → connect() (calls; EXTRACTED)
- batch_reassign() → BatchRequest (references; EXTRACTED)
- batch_reassign() → connect() (calls; EXTRACTED)
- build_tasks() → connect() (calls; EXTRACTED)
- change_task() → connect() (calls; EXTRACTED)
- react-router-dom@^6.28.0 → react-router-dom (declares; EXTRACTED)
- writer() → animal() (indirect_call; INFERRED)
- mount() → decision_endpoint() (calls; EXTRACTED)
- chat_telemetry.py → decision_endpoint() (contains; EXTRACTED)
- decision_endpoint() → decorate() (indirect_call; INFERRED)
- Receipt for the actual returned transaction result, after handler exit. → decision_endpoint() (rationale_for; EXTRACTED)
- main.py → adoption_routes.py (imports_from; EXTRACTED)
- main.py → ai_tools.py (imports_from; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/services/api.ts — L8, L125, L161 (3 matches)
- backend/adoption_routes.py — L69, L73 (2 matches)
- backend/ai_tools.py — L146, L158 (2 matches)
- backend/bifor_http.py — L86, L93, L128 (3 matches)
- backend/chat_agent.py — L499, L507, L1573, L1581 (9 matches)
- backend/main.py — L58, L252, L255, L261 (46 matches)
- backend/recovery_routes.py — L27, L36, L43, L49 (24 matches)
- backend/shelter_chat.py — L245, L481 (2 matches)
- backend/smart_tools.py — L184, L191, L278, L300 (14 matches)
- backend/weekly_schedule.py — L817, L847, L870, L938 (29 matches)
- frontend/src/App.tsx — L61, L85 (2 matches)
- frontend/src/components/animals/AnimalForm.tsx — L70 (1 matches)
- frontend/src/components/animals/BiforReview.tsx — L28, L42 (2 matches)
- frontend/src/components/common/AmendmentPhotos.tsx — L5 (1 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L8, L14, L16 (3 matches)
- frontend/src/components/common/ShelterChat.tsx — L78, L202 (2 matches)
- frontend/src/components/common/SmartPanels.tsx — L56, L86, L119 (3 matches)
- frontend/src/components/common/TaskPhotos.tsx — L10 (1 matches)
