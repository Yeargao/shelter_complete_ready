# frontend/src/components/common/ScheduleCalendar.tsx

Source SHA: `02a01e74c65f4598127207fb3999d91ef98de2e2`

## Purpose
Reusable UI components.

## Modification constraints
Check all consumers, responsive behavior, accessibility and semantic colors.

## Entry points and symbols
- ScheduleCalendar.tsx — `frontend/src/components/common/ScheduleCalendar.tsx:L1`
- .start() — `frontend/src/components/common/ScheduleCalendar.tsx:L10`
- .end() — `frontend/src/components/common/ScheduleCalendar.tsx:L11`
- .canMove() — `frontend/src/components/common/ScheduleCalendar.tsx:L12`
- .reason() — `frontend/src/components/common/ScheduleCalendar.tsx:L13`
- .drop() — `frontend/src/components/common/ScheduleCalendar.tsx:L14`
- .hover() — `frontend/src/components/common/ScheduleCalendar.tsx:L15`
- priorityName — `frontend/src/components/common/ScheduleCalendar.tsx:L18`
- ScheduleCalendar() — `frontend/src/components/common/ScheduleCalendar.tsx:L20`
- gridOffset() — `frontend/src/components/common/ScheduleCalendar.tsx:L37`
- slotHeight() — `frontend/src/components/common/ScheduleCalendar.tsx:L38`
- taskEnd() — `frontend/src/components/common/ScheduleCalendar.tsx:L40`
- ScheduleColumn — `frontend/src/components/common/ScheduleCalendar.tsx:L8`
- DragControls — `frontend/src/components/common/ScheduleCalendar.tsx:L9`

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
