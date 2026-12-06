# frontend/src/components/common/ScheduleCalendar.tsx

Source SHA: `44831f003f0fa62520888c5205e9b697d1bbb608`

## Purpose
Reusable UI components.

## Modification constraints
Check all consumers, responsive behavior, accessibility and semantic colors.

## Entry points and symbols
- ScheduleCalendar.tsx — `frontend/src/components/common/ScheduleCalendar.tsx:L1`
- ScheduleColumn — `frontend/src/components/common/ScheduleCalendar.tsx:L10`
- DragControls — `frontend/src/components/common/ScheduleCalendar.tsx:L11`
- .start() — `frontend/src/components/common/ScheduleCalendar.tsx:L12`
- .end() — `frontend/src/components/common/ScheduleCalendar.tsx:L13`
- .canMove() — `frontend/src/components/common/ScheduleCalendar.tsx:L14`
- .reason() — `frontend/src/components/common/ScheduleCalendar.tsx:L15`
- .drop() — `frontend/src/components/common/ScheduleCalendar.tsx:L16`
- .touch() — `frontend/src/components/common/ScheduleCalendar.tsx:L19`
- priorityName — `frontend/src/components/common/ScheduleCalendar.tsx:L22`
- ScheduleCalendar() — `frontend/src/components/common/ScheduleCalendar.tsx:L24`
- clearTarget() — `frontend/src/components/common/ScheduleCalendar.tsx:L30`
- gridOffset() — `frontend/src/components/common/ScheduleCalendar.tsx:L45`
- slotHeight() — `frontend/src/components/common/ScheduleCalendar.tsx:L46`
- taskEnd() — `frontend/src/components/common/ScheduleCalendar.tsx:L48`

## Cross-module dependency leads
- in: `frontend/src/pages/ResourcePage.tsx` (calls)
- in: `frontend/src/pages/ResourcePage.tsx` (imports)
- in: `frontend/src/pages/ResourcePage.tsx` (imports_from)
- in: `frontend/src/pages/StaffHome.tsx` (calls)
- in: `frontend/src/pages/StaffHome.tsx` (imports)
- in: `frontend/src/pages/StaffHome.tsx` (imports_from)
- out: `frontend/package.json` (imports_from)
- out: `frontend/src/components/common/TouchDragHandle.tsx` (calls)
- out: `frontend/src/components/common/TouchDragHandle.tsx` (imports)
- out: `frontend/src/components/common/TouchDragHandle.tsx` (imports_from)
- out: `frontend/src/components/common/scheduleDates.ts` (calls)
- out: `frontend/src/components/common/scheduleDates.ts` (imports)
- out: `frontend/src/components/common/scheduleDates.ts` (imports_from)
- out: `frontend/src/components/common/taskPresentation.ts` (calls)
- out: `frontend/src/components/common/taskPresentation.ts` (imports)
- out: `frontend/src/components/common/taskPresentation.ts` (imports_from)
- out: `frontend/src/components/common/timelineLayout.ts` (calls)
- out: `frontend/src/components/common/timelineLayout.ts` (imports)
- out: `frontend/src/components/common/timelineLayout.ts` (imports_from)
- out: `frontend/src/services/api.ts` (imports)
- out: `frontend/src/services/api.ts` (imports_from)

## Test leads (verify actual coverage)
- No direct static match; consult browser-acceptance or relevant topic index.
