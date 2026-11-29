# frontend-layout

Source SHA: `76621233a4ad275b957e8585fbbbc5c7134a7236`

Matched 90 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- ScheduleCalendar.tsx — `frontend/src/components/common/ScheduleCalendar.tsx:L1`
- ScheduleCalendar() — `frontend/src/components/common/ScheduleCalendar.tsx:L20`
- timelineLayout.ts — `frontend/src/components/common/timelineLayout.ts:L1`
- Inclusive range in Taipei calendar dates. Reject invalid/unsupported explicit… — `backend/chat_intent.py:L92`
- Explain the actual workbench, not the chatbot draft, using the shared… — `backend/chat_workflows.py:L31`
- calendar — `:?`
- seed_workbench() — `tests/capture_n3_ux.py:L21`
- .test_e2e_17_mobile_chat_layout_and_confirmation() — `tests/test_chatbot_browser_acceptance.py:L518`
- DragControls — `frontend/src/components/common/ScheduleCalendar.tsx:L9`
- .canMove() — `frontend/src/components/common/ScheduleCalendar.tsx:L12`
- .drop() — `frontend/src/components/common/ScheduleCalendar.tsx:L14`
- .end() — `frontend/src/components/common/ScheduleCalendar.tsx:L11`
- .hover() — `frontend/src/components/common/ScheduleCalendar.tsx:L15`
- .reason() — `frontend/src/components/common/ScheduleCalendar.tsx:L13`
- .start() — `frontend/src/components/common/ScheduleCalendar.tsx:L10`
- priorityName — `frontend/src/components/common/ScheduleCalendar.tsx:L18`
- gridOffset() — `frontend/src/components/common/ScheduleCalendar.tsx:L37`
- slotHeight() — `frontend/src/components/common/ScheduleCalendar.tsx:L38`
- taskEnd() — `frontend/src/components/common/ScheduleCalendar.tsx:L40`
- ScheduleColumn — `frontend/src/components/common/ScheduleCalendar.tsx:L8`
- TimeColumn — `frontend/src/components/common/timelineLayout.ts:L3`
- TimeInterval — `frontend/src/components/common/timelineLayout.ts:L2`
- timelineColumns() — `frontend/src/components/common/timelineLayout.ts:L4`
- flush() — `frontend/src/components/common/timelineLayout.ts:L9`
- AgentEvaluation.tsx — `frontend/src/pages/AgentEvaluation.tsx:L1`
- AgentEvaluation() — `frontend/src/pages/AgentEvaluation.tsx:L6`
- run() — `frontend/src/pages/AgentEvaluation.tsx:L10`
- careFlows — `frontend/src/pages/AgentEvaluation.tsx:L3`
- Evaluation — `frontend/src/pages/AgentEvaluation.tsx:L5`
- Metric — `frontend/src/pages/AgentEvaluation.tsx:L4`
- AnimalCreate.tsx — `frontend/src/pages/AnimalCreate.tsx:L1`
- AnimalCreate() — `frontend/src/pages/AnimalCreate.tsx:L2`
- AnimalDetail.tsx — `frontend/src/pages/AnimalDetail.tsx:L1`
- AnimalDetail() — `frontend/src/pages/AnimalDetail.tsx:L13`
- healthLabel() — `frontend/src/pages/AnimalDetail.tsx:L12`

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
- DragControls → .hover() (method; EXTRACTED)
- DragControls → .reason() (method; EXTRACTED)
- DragControls → .start() (method; EXTRACTED)
- ScheduleCalendar() → gridOffset() (contains; EXTRACTED)
- ScheduleCalendar() → slotHeight() (contains; EXTRACTED)
- ScheduleCalendar() → taskEnd() (contains; EXTRACTED)
- ScheduleCalendar() → timelineColumns() (calls; EXTRACTED)
- slotHeight() → gridOffset() (calls; EXTRACTED)
- timelineLayout.ts → TimeColumn (contains; EXTRACTED)
- timelineLayout.ts → TimeInterval (contains; EXTRACTED)
- timelineLayout.ts → timelineColumns() (contains; EXTRACTED)
- timelineColumns() → flush() (contains; EXTRACTED)
- AgentEvaluation.tsx → AgentEvaluation() (contains; EXTRACTED)
- AgentEvaluation.tsx → careFlows (contains; EXTRACTED)
- AgentEvaluation.tsx → Evaluation (contains; EXTRACTED)
- AgentEvaluation.tsx → Metric (contains; EXTRACTED)
- AgentEvaluation() → run() (contains; EXTRACTED)
- AnimalCreate.tsx → AnimalCreate() (contains; EXTRACTED)
- AnimalDetail.tsx → AnimalDetail() (contains; EXTRACTED)
- AnimalDetail.tsx → healthLabel() (contains; EXTRACTED)
- AnimalDetail() → healthLabel() (calls; EXTRACTED)
- Inclusive range in Taipei calendar dates. Reject invalid/unsupported explicit… → dates() (rationale_for; EXTRACTED)
- Explain the actual workbench, not the chatbot draft, using the shared… → care_task_steps() (rationale_for; EXTRACTED)
- main.py → calendar (imports; EXTRACTED)
- App.tsx → AgentEvaluation.tsx (imports_from; EXTRACTED)
- App.tsx → AgentEvaluation() (imports; EXTRACTED)
- App.tsx → AnimalCreate.tsx (imports_from; EXTRACTED)
- App.tsx → AnimalCreate() (imports; EXTRACTED)
- App.tsx → AnimalDetail.tsx (imports_from; EXTRACTED)
- App.tsx → AnimalDetail() (imports; EXTRACTED)
- App() → AgentEvaluation() (calls; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/components/common/DailyTimeline.css — L9, L16, L24, L25 (20 matches)
- frontend/src/components/common/ShelterChat.css — L1, L4, L5, L7 (8 matches)
- frontend/src/components/common/SmartPanels.css — L2, L4, L11, L12 (8 matches)
- frontend/src/index.css — L3, L5, L25, L26 (10 matches)
- frontend/src/mobile.css — L5, L7, L11, L12 (14 matches)
- frontend/src/pages/HealthPage.css — L2 (1 matches)
- frontend/src/pages/ResourceBoard.css — L2, L4, L7, L9 (19 matches)
- frontend/src/pages/StaffHome.css — L7, L10, L14, L23 (12 matches)
- frontend/src/ux.css — L2, L3, L5, L7 (10 matches)
- frontend/src/App.tsx — L103, L104, L106, L108 (8 matches)
- frontend/src/components/animals/AnimalForm.tsx — L34, L65, L68, L69 (11 matches)
- frontend/src/components/common/CameraCapture.tsx — L92, L95, L96, L97 (10 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L11, L20, L23, L24 (7 matches)
- frontend/src/components/common/DailyTimeline.tsx — L59, L60, L61, L62 (15 matches)
- frontend/src/components/common/LlmUsage.tsx — L20, L26, L32, L33 (5 matches)
- frontend/src/components/common/ResourceOverview.tsx — L22, L24, L25, L26 (8 matches)
- frontend/src/components/common/ScheduleCalendar.tsx — L41, L42, L43, L44 (14 matches)
- frontend/src/components/common/ShelterChat.tsx — L139, L142, L143, L144 (26 matches)
