# frontend-layout

Source SHA: `e3d4ae3e4a8b1f958a0c3f6e15d3c703a2e90c17`

Matched 86 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- ScheduleCalendar.tsx — `frontend/src/components/common/ScheduleCalendar.tsx:L1`
- ScheduleCalendar() — `frontend/src/components/common/ScheduleCalendar.tsx:L20`
- timelineLayout.ts — `frontend/src/components/common/timelineLayout.ts:L1`
- Inclusive range in Taipei calendar dates. Reject invalid/unsupported explicit… — `backend/chat_intent.py:L92`
- Explain the actual workbench, not the chatbot draft, using the shared… — `backend/chat_workflows.py:L31`
- calendar — `:?`
- .test_e2e_17_mobile_chat_layout_and_confirmation() — `tests/test_chatbot_browser_acceptance.py:L381`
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
- tri() — `frontend/src/pages/AnimalDetail.tsx:L11`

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
- AnimalDetail.tsx → tri() (contains; EXTRACTED)
- AnimalDetail() → healthLabel() (calls; EXTRACTED)
- AnimalDetail() → tri() (calls; EXTRACTED)
- Inclusive range in Taipei calendar dates. Reject invalid/unsupported explicit… → dates() (rationale_for; EXTRACTED)
- Explain the actual workbench, not the chatbot draft, using the shared… → care_task_steps() (rationale_for; EXTRACTED)
- main.py → calendar (imports; EXTRACTED)
- App.tsx → AgentEvaluation.tsx (imports_from; EXTRACTED)
- App.tsx → AgentEvaluation() (imports; EXTRACTED)
- App.tsx → AnimalCreate.tsx (imports_from; EXTRACTED)
- App.tsx → AnimalCreate() (imports; EXTRACTED)
- App.tsx → AnimalDetail.tsx (imports_from; EXTRACTED)
