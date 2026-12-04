# frontend-layout

Source SHA: `7e12226d6fb478b2a5d28bad5f28579f7f20819c`

Matched 103 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- ScheduleCalendar.tsx — `frontend/src/components/common/ScheduleCalendar.tsx:L1`
- ScheduleCalendar() — `frontend/src/components/common/ScheduleCalendar.tsx:L21`
- timelineLayout.ts — `frontend/src/components/common/timelineLayout.ts:L1`
- Inclusive range in Taipei calendar dates. Reject invalid/unsupported explicit… — `backend/chat_intent.py:L92`
- Explain the actual workbench, not the chatbot draft, using the shared… — `backend/chat_workflows.py:L36`
- calendar — `:?`
- seed_workbench() — `tests/capture_n3_ux.py:L21`
- .test_e2e_17_mobile_chat_layout_and_confirmation() — `tests/test_chatbot_browser_acceptance.py:L918`
- .test_premerge_drag_preview_and_calendar_geometry() — `tests/test_chatbot_browser_acceptance.py:L947`
- DragControls — `frontend/src/components/common/ScheduleCalendar.tsx:L10`
- .canMove() — `frontend/src/components/common/ScheduleCalendar.tsx:L13`
- .drop() — `frontend/src/components/common/ScheduleCalendar.tsx:L15`
- .end() — `frontend/src/components/common/ScheduleCalendar.tsx:L12`
- .reason() — `frontend/src/components/common/ScheduleCalendar.tsx:L14`
- .start() — `frontend/src/components/common/ScheduleCalendar.tsx:L11`
- priorityName — `frontend/src/components/common/ScheduleCalendar.tsx:L19`
- clearTarget() — `frontend/src/components/common/ScheduleCalendar.tsx:L27`
- gridOffset() — `frontend/src/components/common/ScheduleCalendar.tsx:L42`
- slotHeight() — `frontend/src/components/common/ScheduleCalendar.tsx:L43`
- taskEnd() — `frontend/src/components/common/ScheduleCalendar.tsx:L45`
- ScheduleColumn — `frontend/src/components/common/ScheduleCalendar.tsx:L9`
- TimeColumn — `frontend/src/components/common/timelineLayout.ts:L3`
- TimeInterval — `frontend/src/components/common/timelineLayout.ts:L2`
- timelineColumns() — `frontend/src/components/common/timelineLayout.ts:L4`
- flush() — `frontend/src/components/common/timelineLayout.ts:L9`
- AgentEvaluation.tsx — `frontend/src/pages/AgentEvaluation.tsx:L1`
- AgentEvaluation() — `frontend/src/pages/AgentEvaluation.tsx:L32`
- examples — `frontend/src/pages/AgentEvaluation.tsx:L5`
- FlowGraph() — `frontend/src/pages/AgentEvaluation.tsx:L19`
- renderNode() — `frontend/src/pages/AgentEvaluation.tsx:L21`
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
- DragControls → .reason() (method; EXTRACTED)
- DragControls → .start() (method; EXTRACTED)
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
- AgentEvaluation.tsx → AgentEvaluation() (contains; EXTRACTED)
- AgentEvaluation.tsx → examples (contains; EXTRACTED)
- AgentEvaluation.tsx → FlowGraph() (contains; EXTRACTED)
- AgentEvaluation() → FlowGraph() (calls; EXTRACTED)
- FlowGraph() → renderNode() (contains; EXTRACTED)
- AnimalCreate.tsx → AnimalCreate() (contains; EXTRACTED)
- AnimalDetail.tsx → AnimalDetail() (contains; EXTRACTED)
- AnimalDetail.tsx → healthLabel() (contains; EXTRACTED)
- AnimalDetail() → healthLabel() (calls; EXTRACTED)
- Inclusive range in Taipei calendar dates. Reject invalid/unsupported explicit… → dates() (rationale_for; EXTRACTED)
- Explain the actual workbench, not the chatbot draft, using the shared… → care_task_steps() (rationale_for; EXTRACTED)
- clinical_record_correction.py → calendar (imports; EXTRACTED)
- preview() → calendar (calls; EXTRACTED)
- verified_insert_preview() → calendar (calls; EXTRACTED)
- main.py → calendar (imports; EXTRACTED)
- App.tsx → AgentEvaluation.tsx (imports_from; EXTRACTED)
- App.tsx → AgentEvaluation() (imports; EXTRACTED)
- App.tsx → AnimalCreate.tsx (imports_from; EXTRACTED)
- App.tsx → AnimalCreate() (imports; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/components/common/DailyTimeline.css — L9, L16, L24, L25 (20 matches)
- frontend/src/components/common/ShelterChat.css — L1, L4, L5, L7 (14 matches)
- frontend/src/components/common/SmartPanels.css — L2, L4, L11, L12 (8 matches)
- frontend/src/index.css — L3, L5, L29, L30 (10 matches)
- frontend/src/mobile.css — L5, L7, L11, L12 (14 matches)
- frontend/src/pages/HealthPage.css — L2 (1 matches)
- frontend/src/pages/ResourceBoard.css — L2, L4, L7, L9 (19 matches)
- frontend/src/pages/StaffHome.css — L7, L10, L14, L23 (14 matches)
- frontend/src/ux.css — L2, L3, L5, L7 (22 matches)
- frontend/src/App.tsx — L104, L105, L107, L109 (8 matches)
- frontend/src/components/animals/AnimalForm.tsx — L34, L65, L68, L69 (11 matches)
- frontend/src/components/common/AmendmentCard.tsx — L8, L9 (2 matches)
- frontend/src/components/common/AmendmentPhotos.tsx — L6, L9 (2 matches)
- frontend/src/components/common/CameraCapture.tsx — L95, L98, L99, L100 (10 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L11, L20, L23, L24 (7 matches)
- frontend/src/components/common/DailyTimeline.tsx — L59, L60, L61, L62 (15 matches)
- frontend/src/components/common/LlmUsage.tsx — L20, L26, L32, L33 (5 matches)
- frontend/src/components/common/NotificationCenter.tsx — L21, L22, L23, L24 (8 matches)
