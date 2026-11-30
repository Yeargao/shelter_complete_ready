# responsive-design

Source SHA: `01e719378ccced88cbf655459cc4438c9cc28208`

Matched 23 nodes; showing 23 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- ScheduleCalendar.tsx — `frontend/src/components/common/ScheduleCalendar.tsx:L1`
- ScheduleCalendar() — `frontend/src/components/common/ScheduleCalendar.tsx:L22`
- Inclusive range in Taipei calendar dates. Reject invalid/unsupported explicit… — `backend/chat_intent.py:L92`
- calendar — `:?`
- frontend_src_mobile — `:?`
- responsive-baseline — `.github/workflows/n3-ux.yml:L21`
- Independent, diagnostic UI baseline at six viewport widths, two roles. — `tests/capture_n3_ux.py:L1`
- .test_e2e_17_mobile_chat_layout_and_confirmation() — `tests/test_chatbot_browser_acceptance.py:L626`
- .test_n3_mobile_assignment_selection_and_focus() — `tests/test_chatbot_browser_acceptance.py:L328`
- .test_premerge_drag_preview_and_calendar_geometry() — `tests/test_chatbot_browser_acceptance.py:L655`
- DragControls — `frontend/src/components/common/ScheduleCalendar.tsx:L10`
- .canMove() — `frontend/src/components/common/ScheduleCalendar.tsx:L13`
- .drop() — `frontend/src/components/common/ScheduleCalendar.tsx:L15`
- .end() — `frontend/src/components/common/ScheduleCalendar.tsx:L12`
- .hover() — `frontend/src/components/common/ScheduleCalendar.tsx:L16`
- .reason() — `frontend/src/components/common/ScheduleCalendar.tsx:L14`
- .start() — `frontend/src/components/common/ScheduleCalendar.tsx:L11`
- priorityName — `frontend/src/components/common/ScheduleCalendar.tsx:L20`
- clearTarget() — `frontend/src/components/common/ScheduleCalendar.tsx:L28`
- gridOffset() — `frontend/src/components/common/ScheduleCalendar.tsx:L43`
- slotHeight() — `frontend/src/components/common/ScheduleCalendar.tsx:L44`
- taskEnd() — `frontend/src/components/common/ScheduleCalendar.tsx:L46`
- ScheduleColumn — `frontend/src/components/common/ScheduleCalendar.tsx:L9`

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
- ScheduleCalendar() → clearTarget() (contains; EXTRACTED)
- ScheduleCalendar() → gridOffset() (contains; EXTRACTED)
- ScheduleCalendar() → slotHeight() (contains; EXTRACTED)
- ScheduleCalendar() → taskEnd() (contains; EXTRACTED)
- slotHeight() → gridOffset() (calls; EXTRACTED)
- Inclusive range in Taipei calendar dates. Reject invalid/unsupported explicit… → dates() (rationale_for; EXTRACTED)
- clinical_record_correction.py → calendar (imports; EXTRACTED)
- preview() → calendar (calls; EXTRACTED)
- verified_insert_preview() → calendar (calls; EXTRACTED)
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

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/components/common/DailyTimeline.css — L1, L4, L9, L22 (16 matches)
- frontend/src/components/common/ShelterChat.css — L2, L11, L25, L32 (6 matches)
- frontend/src/components/common/SmartPanels.css — L5, L6, L12, L19 (5 matches)
- frontend/src/index.css — L3, L11, L19, L22 (20 matches)
- frontend/src/mobile.css — L3, L7, L8, L11 (11 matches)
- frontend/src/pages/ResourceBoard.css — L10, L24, L30, L31 (16 matches)
- frontend/src/pages/StaffHome.css — L7, L8, L11, L16 (18 matches)
- frontend/src/ux.css — L11, L12, L14, L21 (14 matches)
- frontend/src/App.tsx — L44 (1 matches)
- frontend/src/components/animals/AnimalForm.tsx — L34, L65, L82 (3 matches)
- frontend/src/components/common/SmartPanels.tsx — L116 (1 matches)
- frontend/src/pages/AnimalDetail.tsx — L31, L34, L35 (3 matches)
- frontend/src/pages/AnimalList.tsx — L17 (1 matches)
- frontend/src/pages/Dashboard.tsx — L14 (1 matches)
- frontend/src/pages/EvaluationPage.tsx — L34, L100, L110, L114 (7 matches)
- frontend/src/pages/ResourcePage.tsx — L40, L41 (2 matches)
- frontend/src/pages/StaffHome.tsx — L180, L181 (2 matches)
