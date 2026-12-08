# interaction-events

Source SHA: `8fd3a1430708ed376acf8f1b7091fe1f4341389e`

Matched 81 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- .test_chat_amendment_confirmation_submits_request_only() — `tests/test_chat_report_drafts.py:L1376`
- TouchDragHandle.tsx — `frontend/src/components/common/TouchDragHandle.tsx:L1`
- TouchDragHandle() — `frontend/src/components/common/TouchDragHandle.tsx:L8`
- A user-submitted replacement for EVERY original clause; never drop a known… — `backend/adoption_priority_policy.py:L151`
- ConfirmInput — `backend/bifor_http.py:L51`
- confirm_check() — `backend/bifor_http.py:L150`
- confirm() — `backend/bifor_intake.py:L91`
- Transactional human confirmation of a server-generated BIFOR check. The… — `backend/bifor_intake.py:L1`
- append_confirmed_photos() — `backend/bifor_showcase_index.py:L88`
- handled() — `backend/chat_agent.py:L512`
- One parser for the exact preview and confirmation; no hidden slots. — `backend/chat_amendment.py:L57`
- confirm() — `backend/chat_drafts.py:L204`
- Persist a validated server-generated command, never client-submitted data. — `backend/chat_drafts.py:L148`
- Receipt for the actual returned transaction result, after handler exit. — `backend/chat_telemetry.py:L40`
- Summarize observable handler results, not hidden model reasoning. This is a… — `backend/chat_telemetry.py:L88`
- confirm() — `backend/clip_intake.py:L371`
- submit_amendment() — `backend/recovery_routes.py:L59`
- submit_correction() — `backend/recovery_routes.py:L143`
- submit() — `backend/report_amendment.py:L161`
- confirm() — `frontend/src/components/animals/BiforReview.tsx:L34`
- confirm() — `frontend/src/components/common/ShelterChat.tsx:L171`
- confirmSetting() — `frontend/src/pages/ResourcePage.tsx:L323`
- submitMove() — `frontend/src/pages/ResourcePage.tsx:L246`
- BiforConfirmation — `frontend/src/services/api.ts:L107`
- BiforConfirmInput — `frontend/src/services/api.ts:L106`
- HTTPRedirectHandler — `:`
- .submit() — `tests/adoption_speed_browser.py:L37`
- .test_seven_widths_and_confirmation() — `tests/bifor_browser.py:L54`
- .confirmation() — `tests/bifor_native_browser.py:L73`
- confirm() — `tests/clip_dual_model_e2e.py:L67`
- .confirm_draft() — `tests/run_hybrid_scenarios.py:L129`
- .test_preview_proposal_remains_unconfirmed() — `tests/test_adoption_semantic_safety.py:L105`
- .confirm() — `tests/test_agent_live_api.py:L64`
- .confirm() — `tests/test_bifor_http.py:L89`
- .confirm() — `tests/test_bifor_intake.py:L24`

## Edges
- confirm_check() → confirm() (calls; EXTRACTED)
- TouchDragHandle.tsx → TouchDragHandle() (contains; EXTRACTED)
- A user-submitted replacement for EVERY original clause; never drop a known… → validate_required_rewrite() (rationale_for; EXTRACTED)
- bifor_http.py → ConfirmInput (contains; EXTRACTED)
- bifor_http.py → confirm() (imports; EXTRACTED)
- bifor_http.py → append_confirmed_photos() (imports; EXTRACTED)
- ConfirmInput → CheckInput (inherits; EXTRACTED)
- mount() → confirm_check() (contains; EXTRACTED)
- mount() → confirm() (calls; EXTRACTED)
- mount() → append_confirmed_photos() (calls; EXTRACTED)
- confirm_check() → load_gallery() (calls; EXTRACTED)
- confirm_check() → manager() (calls; EXTRACTED)
- confirm_check() → material() (calls; EXTRACTED)
- confirm_check() → model_for() (calls; EXTRACTED)
- confirm_check() → revision() (indirect_call; INFERRED)
- confirm_check() → writer() (indirect_call; INFERRED)
- confirm_check() → settings() (calls; EXTRACTED)
- confirm_check() → initialize() (calls; EXTRACTED)
- confirm_check() → is_showcase_path() (calls; EXTRACTED)
- writer() → append_confirmed_photos() (calls; EXTRACTED)
- bifor_intake.py → confirm() (contains; EXTRACTED)
- confirm() → CheckConflict (calls; EXTRACTED)
- confirm() → _manager() (calls; EXTRACTED)
- confirm() → _now() (calls; EXTRACTED)
- confirm() → payload_digest() (calls; EXTRACTED)
- confirm() → _transaction() (calls; EXTRACTED)
- confirm() → json (calls; EXTRACTED)
- Transactional human confirmation of a server-generated BIFOR check. The… → bifor_intake.py (rationale_for; EXTRACTED)
- Recheck latest revision inside the same write transaction; consume once.… → confirm() (rationale_for; EXTRACTED)
- bifor_showcase_index.py → append_confirmed_photos() (contains; EXTRACTED)
- append_confirmed_photos() → decode_crop() (calls; EXTRACTED)
- append_confirmed_photos() → CheckConflict (calls; EXTRACTED)
- append_confirmed_photos() → put_vector() (calls; EXTRACTED)
- append_confirmed_photos() → hashlib (calls; EXTRACTED)
- append_confirmed_photos() → json (calls; EXTRACTED)
- chat() → handled() (contains; EXTRACTED)
- handled() → record_function() (calls; EXTRACTED)
- report_draft() → confirm() (calls; EXTRACTED)
- One parser for the exact preview and confirmation; no hidden slots. → parse_canonical() (rationale_for; EXTRACTED)
- chat_drafts.py → confirm() (contains; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/App.tsx — L147, L150, L165, L170 (9 matches)
- frontend/src/components/animals/AnimalForm.tsx — L59, L79, L80, L81 (23 matches)
- frontend/src/components/animals/BiforReview.tsx — L56, L59, L60, L61 (10 matches)
- frontend/src/components/common/CameraCapture.tsx — L101, L102, L104, L105 (7 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L26, L27, L28 (3 matches)
- frontend/src/components/common/DailyTimeline.tsx — L67, L80 (2 matches)
- frontend/src/components/common/LeaveEditor.tsx — L21, L23, L25, L27 (8 matches)
- frontend/src/components/common/NotificationCenter.tsx — L35, L36, L39, L44 (7 matches)
- frontend/src/components/common/ScheduleCalendar.tsx — L83, L90, L108, L109 (4 matches)
- frontend/src/components/common/ShelterChat.tsx — L70, L72, L73, L220 (17 matches)
- frontend/src/components/common/SmartPanels.tsx — L23, L36, L51, L78 (5 matches)
- frontend/src/components/common/TouchDragHandle.tsx — L47 (1 matches)
- frontend/src/pages/AdoptionPage.tsx — L24, L40, L42, L46 (12 matches)
- frontend/src/pages/AnimalCreate.tsx — L5 (1 matches)
- frontend/src/pages/AnimalDetail.tsx — L28, L32, L36 (3 matches)
- frontend/src/pages/AnimalList.tsx — L20 (1 matches)
- frontend/src/pages/HealthPage.tsx — L27, L28 (2 matches)
- frontend/src/pages/ResourcePage.tsx — L114, L124, L415, L424 (68 matches)
