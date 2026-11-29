# responsive-design

Source SHA: `0f67b46cbbf5471de07ae12a1f208460ab2c2b35`

Matched 21 nodes; showing 21 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- ScheduleCalendar.tsx — `frontend/src/components/common/ScheduleCalendar.tsx:L1`
- ScheduleCalendar() — `frontend/src/components/common/ScheduleCalendar.tsx:L20`
- Inclusive range in Taipei calendar dates. Reject invalid/unsupported explicit… — `backend/chat_intent.py:L92`
- calendar — `:?`
- frontend_src_mobile — `:?`
- responsive-baseline — `.github/workflows/n3-ux.yml:L15`
- Independent, diagnostic UI baseline at six viewport widths, two roles. — `tests/capture_n3_ux.py:L1`
- .test_e2e_17_mobile_chat_layout_and_confirmation() — `tests/test_chatbot_browser_acceptance.py:L518`
- .test_n3_mobile_assignment_selection_and_focus() — `tests/test_chatbot_browser_acceptance.py:L326`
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

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/components/common/DailyTimeline.css — L1, L4, L9, L22 (16 matches)
- frontend/src/components/common/ShelterChat.css — L2, L11, L25, L32 (6 matches)
- frontend/src/components/common/SmartPanels.css — L5, L6, L12, L19 (5 matches)
- frontend/src/index.css — L3, L11, L19, L22 (19 matches)
- frontend/src/mobile.css — L3, L7, L8, L11 (11 matches)
- frontend/src/pages/ResourceBoard.css — L10, L24, L30, L31 (15 matches)
- frontend/src/pages/StaffHome.css — L7, L8, L11, L16 (16 matches)
- frontend/src/ux.css — L11, L12, L14, L21 (4 matches)
- frontend/src/App.tsx — L43 (1 matches)
- frontend/src/components/animals/AnimalForm.tsx — L34, L65, L82 (3 matches)
- frontend/src/components/common/SmartPanels.tsx — L116 (1 matches)
- frontend/src/pages/AnimalDetail.tsx — L31, L34, L35 (3 matches)
- frontend/src/pages/AnimalList.tsx — L17 (1 matches)
- frontend/src/pages/Dashboard.tsx — L10 (1 matches)
- frontend/src/pages/EvaluationPage.tsx — L34, L100, L110, L114 (7 matches)
- frontend/src/pages/ResourcePage.tsx — L38, L39 (2 matches)
- frontend/src/pages/StaffHome.tsx — L185, L186 (2 matches)
