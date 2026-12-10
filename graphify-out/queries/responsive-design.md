# responsive-design

Source SHA: `eb511511a94f5172495d20b7950e63d1db3cc78a`

Matched 28 nodes; showing 28 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- ScheduleCalendar.tsx — `frontend/src/components/common/ScheduleCalendar.tsx:L1`
- ScheduleCalendar() — `frontend/src/components/common/ScheduleCalendar.tsx:L24`
- Inclusive range in Taipei calendar dates. Reject invalid/unsupported explicit… — `backend/chat_intent.py:L92`
- calendar — `:?`
- frontend_src_mobile — `:?`
- responsive-baseline — `.github/workflows/n3-ux.yml:L16`
- responsive-baseline — `.github/workflows/resource-browser-native-acceptance.yml:L76`
- Independent, diagnostic UI baseline at seven viewport widths, two roles. — `tests/capture_n3_ux.py:L1`
- .test_cdx_incident_mobile_draft_requires_confirmation() — `tests/test_chatbot_browser_acceptance.py:L1271`
- .test_e2e_17_mobile_chat_layout_and_confirmation() — `tests/test_chatbot_browser_acceptance.py:L1262`
- .test_mobile_amendment_composer_tracks_bound_slot() — `tests/test_chatbot_browser_acceptance.py:L1059`
- .test_n3_mobile_assignment_selection_and_focus() — `tests/test_chatbot_browser_acceptance.py:L801`
- .test_n3_mobile_assistant_dock_preserves_bottom_content_and_focus() — `tests/test_chatbot_browser_acceptance.py:L509`
- .test_premerge_drag_preview_and_calendar_geometry() — `tests/test_chatbot_browser_acceptance.py:L1311`
- .test_preview_dashboard_and_mobile_navigation_drawer() — `tests/test_chatbot_browser_acceptance.py:L630`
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

## Edges
- ScheduleCalendar.tsx → DragControls (contains; EXTRACTED)
- ScheduleCalendar.tsx → priorityName (contains; EXTRACTED)
- ScheduleCalendar.tsx → ScheduleCalendar() (contains; EXTRACTED)
- ScheduleCalendar.tsx → ScheduleColumn (contains; EXTRACTED)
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
- ScheduleCalendar.tsx → TouchDragHandle.tsx (imports_from; EXTRACTED)
- ScheduleCalendar.tsx → TouchDrag (imports; EXTRACTED)
- ScheduleCalendar.tsx → TouchDragHandle() (imports; EXTRACTED)
- ScheduleCalendar.tsx → frontend_src_pages_resourceboard (imports_from; EXTRACTED)
- ScheduleCalendar.tsx → api.ts (imports_from; EXTRACTED)
- ScheduleCalendar.tsx → WeeklyShift (imports; EXTRACTED)
- ScheduleCalendar.tsx → WeeklyTask (imports; EXTRACTED)
- ScheduleCalendar.tsx → react (imports_from; EXTRACTED)
- ScheduleCalendar() → gridTime() (calls; EXTRACTED)
- ScheduleCalendar() → timeGrid() (calls; EXTRACTED)
- ScheduleCalendar() → displayTaskLabel() (calls; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/approved-layout.css — L5, L6, L13, L14 (63 matches)
- frontend/src/components/common/DailyTimeline.css — L1, L4, L9, L22 (16 matches)
- frontend/src/components/common/ShelterChat.css — L2, L11, L25, L32 (12 matches)
- frontend/src/components/common/SmartPanels.css — L5, L6, L12, L19 (5 matches)
- frontend/src/index.css — L3, L11, L14, L15 (36 matches)
- frontend/src/mobile.css — L3, L7, L8, L11 (11 matches)
- frontend/src/pages/AgentEvaluation.css — L4, L25, L78, L210 (6 matches)
- frontend/src/pages/ResourceBoard.css — L10, L24, L30, L31 (37 matches)
- frontend/src/pages/StaffHome.css — L7, L8, L11, L16 (18 matches)
- frontend/src/ux.css — L11, L12, L14, L21 (18 matches)
- frontend/src/App.tsx — L84 (1 matches)
- frontend/src/components/animals/AnimalForm.tsx — L59, L80, L96, L114 (5 matches)
- frontend/src/components/common/SmartPanels.tsx — L116 (1 matches)
- frontend/src/pages/ResourcePage.tsx — L183, L184, L185 (3 matches)
- frontend/src/pages/StaffHome.tsx — L185, L186 (2 matches)
