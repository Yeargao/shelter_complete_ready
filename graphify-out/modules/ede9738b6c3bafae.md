# frontend/src/components/common/ScheduleCalendar.tsx

Source SHA: `4c6bc480620c2e86f183166dd7f958e2b4382e94`

## Purpose
Reusable UI components.

## Modification constraints
Check all consumers, responsive behavior, accessibility and semantic colors.

## Entry points and symbols
- ScheduleCalendar.tsx — `frontend/src/components/common/ScheduleCalendar.tsx:L1`
- DragControls — `frontend/src/components/common/ScheduleCalendar.tsx:L10`
- .start() — `frontend/src/components/common/ScheduleCalendar.tsx:L11`
- .end() — `frontend/src/components/common/ScheduleCalendar.tsx:L12`
- .canMove() — `frontend/src/components/common/ScheduleCalendar.tsx:L13`
- .reason() — `frontend/src/components/common/ScheduleCalendar.tsx:L14`
- .drop() — `frontend/src/components/common/ScheduleCalendar.tsx:L15`
- .hover() — `frontend/src/components/common/ScheduleCalendar.tsx:L16`
- priorityName — `frontend/src/components/common/ScheduleCalendar.tsx:L20`
- ScheduleCalendar() — `frontend/src/components/common/ScheduleCalendar.tsx:L22`
- clearTarget() — `frontend/src/components/common/ScheduleCalendar.tsx:L28`
- gridOffset() — `frontend/src/components/common/ScheduleCalendar.tsx:L43`
- slotHeight() — `frontend/src/components/common/ScheduleCalendar.tsx:L44`
- taskEnd() — `frontend/src/components/common/ScheduleCalendar.tsx:L46`
- ScheduleColumn — `frontend/src/components/common/ScheduleCalendar.tsx:L9`

## Cross-module dependency leads
- in: `frontend/src/pages/ResourcePage.tsx` (calls)
- in: `frontend/src/pages/ResourcePage.tsx` (imports)
- in: `frontend/src/pages/ResourcePage.tsx` (imports_from)
- in: `frontend/src/pages/StaffHome.tsx` (calls)
- in: `frontend/src/pages/StaffHome.tsx` (imports)
- in: `frontend/src/pages/StaffHome.tsx` (imports_from)
- out: `frontend/package.json` (imports_from)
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
