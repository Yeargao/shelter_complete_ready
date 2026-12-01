# frontend/src/components/common/ScheduleCalendar.tsx

Source SHA: `e5fd144e17dc9e3f03de6a2c1da4ec60c30df035`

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
- priorityName — `frontend/src/components/common/ScheduleCalendar.tsx:L19`
- ScheduleCalendar() — `frontend/src/components/common/ScheduleCalendar.tsx:L21`
- clearTarget() — `frontend/src/components/common/ScheduleCalendar.tsx:L27`
- gridOffset() — `frontend/src/components/common/ScheduleCalendar.tsx:L42`
- slotHeight() — `frontend/src/components/common/ScheduleCalendar.tsx:L43`
- taskEnd() — `frontend/src/components/common/ScheduleCalendar.tsx:L45`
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
