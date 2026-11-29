# responsive-design

Source SHA: `8c2c91931746a0469b2f7ad450c1f4945551f33c`

Matched 18 nodes; showing 18 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- ScheduleCalendar.tsx — `frontend/src/components/common/ScheduleCalendar.tsx:L1`
- ScheduleCalendar() — `frontend/src/components/common/ScheduleCalendar.tsx:L20`
- Inclusive range in Taipei calendar dates. Reject invalid/unsupported explicit… — `backend/chat_intent.py:L92`
- calendar — `:?`
- frontend_src_mobile — `:?`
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

## Edges
- ScheduleCalendar.tsx → DragControls (contains; EXTRACTED)
- ScheduleCalendar.tsx → priorityName (contains; EXTRACTED)
- ScheduleCalendar.tsx → ScheduleCalendar() (contains; EXTRACTED)
- ScheduleCalendar.tsx → ScheduleColumn (contains; EXTRACTED)
- DragControls → .canMove() (method; EXTRACTED)
- DragControls → .drop() (method; EXTRACTED)
- DragControls → .end() (method; EXTRACTED)
- DragControls → .hover() (method; EXTRACTED)
- DragControls → .reason() (method; EXTRACTED)
- DragControls → .start() (method; EXTRACTED)
- ScheduleCalendar() → gridOffset() (contains; EXTRACTED)
- ScheduleCalendar() → slotHeight() (contains; EXTRACTED)
- ScheduleCalendar() → taskEnd() (contains; EXTRACTED)
- slotHeight() → gridOffset() (calls; EXTRACTED)
- Inclusive range in Taipei calendar dates. Reject invalid/unsupported explicit… → dates() (rationale_for; EXTRACTED)
- main.py → calendar (imports; EXTRACTED)
- App.tsx → frontend_src_mobile (imports_from; EXTRACTED)
- ScheduleCalendar.tsx → scheduleDates.ts (imports_from; EXTRACTED)
- ScheduleCalendar.tsx → gridTime() (imports; EXTRACTED)
- ScheduleCalendar.tsx → lunchBreak (imports; EXTRACTED)
- ScheduleCalendar.tsx → timeGrid() (imports; EXTRACTED)
- ScheduleCalendar.tsx → taskPresentation.ts (imports_from; EXTRACTED)
- ScheduleCalendar.tsx → displayTaskLabel() (imports; EXTRACTED)
- ScheduleCalendar.tsx → timelineLayout.ts (imports_from; EXTRACTED)
- ScheduleCalendar.tsx → timelineColumns() (imports; EXTRACTED)
- ScheduleCalendar.tsx → frontend_src_pages_resourceboard (imports_from; EXTRACTED)
- ScheduleCalendar.tsx → api.ts (imports_from; EXTRACTED)
- ScheduleCalendar.tsx → WeeklyShift (imports; EXTRACTED)
- ScheduleCalendar.tsx → WeeklyTask (imports; EXTRACTED)
- ScheduleCalendar.tsx → react (imports_from; EXTRACTED)
- ScheduleCalendar() → gridTime() (calls; EXTRACTED)
- ScheduleCalendar() → timeGrid() (calls; EXTRACTED)
- ScheduleCalendar() → displayTaskLabel() (calls; EXTRACTED)
- ScheduleCalendar() → timelineColumns() (calls; EXTRACTED)
- taskEnd() → timeGrid() (calls; EXTRACTED)
- ResourcePage.tsx → ScheduleCalendar.tsx (imports_from; EXTRACTED)
- ResourcePage.tsx → priorityName (imports; EXTRACTED)
- ResourcePage.tsx → ScheduleCalendar() (imports; EXTRACTED)
- ResourcePage() → ScheduleCalendar() (calls; EXTRACTED)
- StaffHome.tsx → ScheduleCalendar.tsx (imports_from; EXTRACTED)
