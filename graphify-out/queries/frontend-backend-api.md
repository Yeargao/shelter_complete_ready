# frontend-backend-api

Source SHA: `9b88688bf863bfe20265ad831907b02c664a744e`

Matched 114 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- decision_endpoint() — `backend/chat_telemetry.py:L39`
- All photo sources, all animal statuses; no limit or external fetch. — `backend/clip_intake.py:L149`
- Fingerprint live photo identities without fetching or loading any model. — `backend/clip_intake.py:L204`
- HTTP routes mounted inside the existing authenticated schedule router. The… — `backend/recovery_routes.py:L1`
- Fetch 162 distinct Austin Animal Center intakes from 2026-10-23 onward. Run… — `backend/tools/import_austin_162.py:L1`
- react-router-dom@^6.28.0 — `frontend/package.json:L16`
- fetch-depth — `.github/workflows/adoption-only-seed.yml:L16`
- fetch-depth — `.github/workflows/chat-agent-regression.yml:L38`
- fetch-depth — `.github/workflows/deployment-gate.yml:L29`
- fetch-depth — `.github/workflows/document-consistency.yml:L33`
- fetch-depth — `.github/workflows/graphify-index.yml:L31`
- fetch-depth — `.github/workflows/resource-browser-native-acceptance.yml:L361`
- fetch-depth — `.github/workflows/resource-mixed-load.yml:L26`
- fetch-depth — `.github/workflows/resource-targeted-performance.yml:L128`
- react-router-dom — `frontend/package.json:L16`
- validate_endpoints() — `tests/generate_runtime_contract.py:L28`
- Bounded semantic-router pilot, NOT full-agent or independent-test-set… — `tests/run_chatbot_semantic_pilot.py:L1`
- .test_shared_router_covers_all_operation_types() — `tests/test_chat_report_drafts.py:L1535`
- .test_literal_endpoint() — `tests/test_document_sync.py:L764`
- Exercise the actual mounted request/notification HTTP endpoints against SQLite.… — `tests/test_recovery_routes.py:L1`
- main.py — `backend/main.py:L1`
- add_staff() — `backend/main.py:L569`
- adoption_source_ids() — `backend/main.py:L273`
- allocate() — `backend/main.py:L947`
- analyze_animal_photo() — `backend/main.py:L1238`
- animal() — `backend/main.py:L446`
- animal_deworming() — `backend/main.py:L646`
- animal_display_row() — `backend/main.py:L283`
- animal_stays() — `backend/main.py:L354`
- animal_vaccinations() — `backend/main.py:L640`
- AnimalExitInput — `backend/main.py:L251`
- AnimalInput — `backend/main.py:L237`
- AnimalReadmitInput — `backend/main.py:L256`
- animals() — `backend/main.py:L324`
- animals_page() — `backend/main.py:L330`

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
- main.py → animals_page() (contains; EXTRACTED)
- animals() → adoption_source_ids() (calls; EXTRACTED)
- animals() → animal_display_row() (calls; EXTRACTED)
- animals_page() → adoption_source_ids() (calls; EXTRACTED)
- animals_page() → animal_display_row() (calls; EXTRACTED)
- react-router-dom@^6.28.0 → react-router-dom (declares; EXTRACTED)
- mount() → decision_endpoint() (calls; EXTRACTED)
- chat_telemetry.py → decision_endpoint() (contains; EXTRACTED)
- decision_endpoint() → decorate() (indirect_call; INFERRED)
- Receipt for the actual returned transaction result, after handler exit. → decision_endpoint() (rationale_for; EXTRACTED)
- All photo sources, all animal statuses; no limit or external fetch. → inventory() (rationale_for; EXTRACTED)
- Fingerprint live photo identities without fetching or loading any model. → hash_gallery() (rationale_for; EXTRACTED)
- main.py → adoption_only_runtime.py (imports_from; EXTRACTED)
- main.py → enabled() (imports; EXTRACTED)
- main.py → is_path() (imports; EXTRACTED)
- main.py → provision() (imports; EXTRACTED)
- main.py → adoption_routes.py (imports_from; EXTRACTED)
- main.py → refresh_showcase_scores() (imports; EXTRACTED)
- main.py → ai_tools.py (imports_from; EXTRACTED)
- main.py → mount() (imports; EXTRACTED)
- main.py → catalog_page() (imports; EXTRACTED)
- main.py → display_item() (imports; EXTRACTED)
- main.py → bifor_http.py (imports_from; EXTRACTED)
- main.py → isolated_enabled() (imports; EXTRACTED)
- main.py → mount() (imports; EXTRACTED)
- main.py → is_showcase_path() (imports; EXTRACTED)
- main.py → preview() (imports; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/services/api.ts — L8, L116, L145, L183 (4 matches)
- backend/adoption_routes.py — L93, L101, L158, L178 (5 matches)
- backend/ai_tools.py — L146, L158 (2 matches)
- backend/bifor_http.py — L102, L109, L149 (3 matches)
- backend/chat_agent.py — L499, L507, L1573, L1581 (9 matches)
- backend/clip_intake.py — L314, L321, L330, L370 (4 matches)
- backend/main.py — L71, L318, L323, L329 (48 matches)
- backend/recovery_routes.py — L27, L36, L43, L49 (24 matches)
- backend/shelter_chat.py — L245, L481 (2 matches)
- backend/smart_tools.py — L184, L191, L278, L300 (14 matches)
- backend/weekly_schedule.py — L467, L497, L520, L588 (31 matches)
- frontend/src/App.tsx — L57, L62, L102, L126 (4 matches)
- frontend/src/components/animals/AnimalForm.tsx — L46, L70, L102 (3 matches)
- frontend/src/components/animals/BiforReview.tsx — L28, L42 (2 matches)
- frontend/src/components/common/AmendmentPhotos.tsx — L5 (1 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L9, L15, L17 (3 matches)
- frontend/src/components/common/ShelterChat.tsx — L79, L203 (2 matches)
- frontend/src/components/common/SmartPanels.tsx — L56, L86, L118 (3 matches)
