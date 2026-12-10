# frontend-layout

Source SHA: `0a42f1229c32492ab167f62797dad52682498158`

Matched 154 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- ScheduleCalendar.tsx — `frontend/src/components/common/ScheduleCalendar.tsx:L1`
- ScheduleCalendar() — `frontend/src/components/common/ScheduleCalendar.tsx:L24`
- timelineLayout.ts — `frontend/src/components/common/timelineLayout.ts:L1`
- Inclusive range in Taipei calendar dates. Reject invalid/unsupported explicit… — `backend/chat_intent.py:L92`
- Explain the actual workbench, not the chatbot draft, using the shared… — `backend/chat_workflows.py:L36`
- calendar — `:?`
- frontend_src_approved_layout — `:?`
- seed_workbench() — `tests/capture_n3_ux.py:L21`
- .test_e2e_17_mobile_chat_layout_and_confirmation() — `tests/test_chatbot_browser_acceptance.py:L1262`
- .test_premerge_drag_preview_and_calendar_geometry() — `tests/test_chatbot_browser_acceptance.py:L1311`
- DragControls — `frontend/src/components/common/ScheduleCalendar.tsx:L11`
- .canMove() — `frontend/src/components/common/ScheduleCalendar.tsx:L14`
- .drop() — `frontend/src/components/common/ScheduleCalendar.tsx:L16`
- .end() — `frontend/src/components/common/ScheduleCalendar.tsx:L13`
- .reason() — `frontend/src/components/common/ScheduleCalendar.tsx:L15`
- .start() — `frontend/src/components/common/ScheduleCalendar.tsx:L12`
- .touch() — `frontend/src/components/common/ScheduleCalendar.tsx:L19`
- priorityName — `frontend/src/components/common/ScheduleCalendar.tsx:L22`
- clearTarget() — `frontend/src/components/common/ScheduleCalendar.tsx:L30`
- gridOffset() — `frontend/src/components/common/ScheduleCalendar.tsx:L45`
- slotHeight() — `frontend/src/components/common/ScheduleCalendar.tsx:L46`
- taskEnd() — `frontend/src/components/common/ScheduleCalendar.tsx:L48`
- ScheduleColumn — `frontend/src/components/common/ScheduleCalendar.tsx:L10`
- TimeColumn — `frontend/src/components/common/timelineLayout.ts:L3`
- TimeInterval — `frontend/src/components/common/timelineLayout.ts:L2`
- timelineColumns() — `frontend/src/components/common/timelineLayout.ts:L4`
- flush() — `frontend/src/components/common/timelineLayout.ts:L9`
- AdoptionAnalysisDetail.tsx — `frontend/src/pages/AdoptionAnalysisDetail.tsx:L1`
- AdoptionAnalysisDetail() — `frontend/src/pages/AdoptionAnalysisDetail.tsx:L15`
- position() — `frontend/src/pages/AdoptionAnalysisDetail.tsx:L42`
- analysisStatusLabel — `frontend/src/pages/AdoptionAnalysisDetail.tsx:L6`
- names — `frontend/src/pages/AdoptionAnalysisDetail.tsx:L10`
- AdoptionPage.tsx — `frontend/src/pages/AdoptionPage.tsx:L1`
- AdoptionPage() — `frontend/src/pages/AdoptionPage.tsx:L122`
- AdoptionResearchQuestionnaire() — `frontend/src/pages/AdoptionPage.tsx:L136`

## Edges
- ScheduleCalendar.tsx → DragControls (contains; EXTRACTED)
- ScheduleCalendar.tsx → priorityName (contains; EXTRACTED)
- ScheduleCalendar.tsx → ScheduleCalendar() (contains; EXTRACTED)
- ScheduleCalendar.tsx → ScheduleColumn (contains; EXTRACTED)
- ScheduleCalendar.tsx → timelineLayout.ts (imports_from; EXTRACTED)
- ScheduleCalendar.tsx → timelineColumns() (imports; EXTRACTED)
- DragControls → .canMove() (method; EXTRACTED)
- DragControls → .drop() (method; EXTRACTED)
- DragControls → .end() (method; EXTRACTED)
- DragControls → .reason() (method; EXTRACTED)
- DragControls → .start() (method; EXTRACTED)
- DragControls → .touch() (method; EXTRACTED)
- ScheduleCalendar() → clearTarget() (contains; EXTRACTED)
- ScheduleCalendar() → gridOffset() (contains; EXTRACTED)
- ScheduleCalendar() → slotHeight() (contains; EXTRACTED)
- ScheduleCalendar() → taskEnd() (contains; EXTRACTED)
- ScheduleCalendar() → timelineColumns() (calls; EXTRACTED)
- slotHeight() → gridOffset() (calls; EXTRACTED)
- timelineLayout.ts → TimeColumn (contains; EXTRACTED)
- timelineLayout.ts → TimeInterval (contains; EXTRACTED)
- timelineLayout.ts → timelineColumns() (contains; EXTRACTED)
- timelineColumns() → flush() (contains; EXTRACTED)
- AdoptionAnalysisDetail.tsx → AdoptionAnalysisDetail() (contains; EXTRACTED)
- AdoptionAnalysisDetail.tsx → analysisStatusLabel (contains; EXTRACTED)
- AdoptionAnalysisDetail.tsx → names (contains; EXTRACTED)
- AdoptionAnalysisDetail() → position() (contains; EXTRACTED)
- AdoptionPage.tsx → AdoptionAnalysisDetail.tsx (imports_from; EXTRACTED)
- AdoptionPage.tsx → analysisStatusLabel (imports; EXTRACTED)
- AdoptionPage.tsx → AdoptionPage() (contains; EXTRACTED)
- AdoptionPage.tsx → AdoptionResearchQuestionnaire() (contains; EXTRACTED)
- Inclusive range in Taipei calendar dates. Reject invalid/unsupported explicit… → dates() (rationale_for; EXTRACTED)
- Explain the actual workbench, not the chatbot draft, using the shared… → care_task_steps() (rationale_for; EXTRACTED)
- clinical_record_correction.py → calendar (imports; EXTRACTED)
- preview() → calendar (calls; EXTRACTED)
- verified_insert_preview() → calendar (calls; EXTRACTED)
- main.py → calendar (imports; EXTRACTED)
- App.tsx → AdoptionAnalysisDetail.tsx (imports_from; EXTRACTED)
- App.tsx → AdoptionAnalysisDetail() (imports; EXTRACTED)
- App.tsx → AdoptionPage.tsx (imports_from; EXTRACTED)
- App.tsx → AdoptionPage() (imports; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/approved-layout.css — L4, L8, L12, L13 (100 matches)
- frontend/src/components/common/DailyTimeline.css — L9, L16, L24, L25 (20 matches)
- frontend/src/components/common/ShelterChat.css — L1, L4, L5, L7 (14 matches)
- frontend/src/components/common/SmartPanels.css — L2, L4, L11, L12 (8 matches)
- frontend/src/index.css — L3, L5, L29, L30 (51 matches)
- frontend/src/mobile.css — L5, L7, L11, L12 (14 matches)
- frontend/src/pages/AgentEvaluation.css — L2, L3, L33, L35 (28 matches)
- frontend/src/pages/HealthPage.css — L2 (1 matches)
- frontend/src/pages/ResourceBoard.css — L2, L4, L7, L9 (33 matches)
- frontend/src/pages/StaffHome.css — L7, L10, L14, L23 (14 matches)
- frontend/src/ux.css — L2, L3, L5, L7 (29 matches)
- frontend/src/App.tsx — L118, L119, L121, L123 (19 matches)
- frontend/src/components/animals/AnimalForm.tsx — L59, L80, L96, L98 (26 matches)
- frontend/src/components/animals/BiforReview.tsx — L50, L54, L55, L56 (16 matches)
- frontend/src/components/common/AmendmentCard.tsx — L8, L9 (2 matches)
- frontend/src/components/common/AmendmentPhotos.tsx — L6, L9 (2 matches)
- frontend/src/components/common/CameraCapture.tsx — L100, L103, L104, L105 (10 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L12, L21, L24, L25 (7 matches)
