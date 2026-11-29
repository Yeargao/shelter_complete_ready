# design-system

Source SHA: `29ef33ee84fae08412fb84cf78888db6e48aebe9`

Matched 4 nodes; showing 4 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- button() — `frontend/src/components/common/SmartPanels.tsx:L23`
- Card() — `frontend/src/pages/EvaluationPage.tsx:L42`
- TaskCard() — `frontend/src/pages/StaffHome.tsx:L28`
- .test_novice_exact_buttons_and_followup() — `tests/test_care_workflow_dialogue.py:L168`

## Edges
- useActions() → button() (contains; EXTRACTED)
- button() → run() (calls; EXTRACTED)
- EvaluationPage.tsx → Card() (contains; EXTRACTED)
- Card() → Adoption() (calls; EXTRACTED)
- Card() → Health() (calls; EXTRACTED)
- Card() → Occupancy() (calls; EXTRACTED)
- EvaluationPage() → Card() (calls; EXTRACTED)
- StaffHome.tsx → TaskCard() (contains; EXTRACTED)
- StaffHome() → TaskCard() (calls; EXTRACTED)
- TaskCard() → CameraCapture() (calls; EXTRACTED)
- TaskCard() → photoFile() (calls; EXTRACTED)
- TaskCard() → taipeiToday() (calls; EXTRACTED)
- TaskCard() → useStored() (calls; EXTRACTED)
- TaskCard() → ErrorView() (calls; EXTRACTED)
- TaskCard() → TaskPhotos() (calls; EXTRACTED)
- TaskCard() → displayTaskLabel() (calls; EXTRACTED)
- TaskCard() → encodePhoto() (indirect_call; INFERRED)
- TaskCard() → PhotoPreview() (calls; EXTRACTED)
- TaskCard() → addPhoto() (contains; EXTRACTED)
- TaskCard() → cancelReport() (contains; EXTRACTED)
- TaskCard() → needsNote() (contains; EXTRACTED)
- TaskCard() → openReport() (contains; EXTRACTED)
- TaskCard() → refresh() (contains; EXTRACTED)
- TaskCard() → resetPhoto() (contains; EXTRACTED)
- TaskCard() → undo() (contains; EXTRACTED)
- CareDialogueTests → .test_novice_exact_buttons_and_followup() (method; EXTRACTED)
- .test_novice_exact_buttons_and_followup() → display_label() (calls; INFERRED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/components/common/DailyTimeline.css — L1, L2, L4, L5 (73 matches)
- frontend/src/components/common/ShelterChat.css — L1, L2, L3, L4 (20 matches)
- frontend/src/components/common/SmartPanels.css — L8, L9, L10, L12 (6 matches)
- frontend/src/index.css — L3, L5, L12, L16 (21 matches)
- frontend/src/mobile.css — L9, L10, L12, L13 (17 matches)
- frontend/src/pages/ResourceBoard.css — L3, L6, L8, L14 (38 matches)
- frontend/src/pages/StaffHome.css — L13, L15, L18, L20 (35 matches)
- frontend/src/ux.css — L2, L3, L4, L5 (15 matches)
- frontend/src/services/api.ts — L66 (1 matches)
- frontend/src/components/common/CameraCapture.tsx — L100, L104 (2 matches)
- frontend/src/components/common/SmartPanels.tsx — L33 (1 matches)
- frontend/src/pages/AnimalDetail.tsx — L28 (1 matches)
- frontend/src/pages/AnimalList.tsx — L17 (1 matches)
- frontend/src/pages/StaffHome.tsx — L142 (1 matches)
