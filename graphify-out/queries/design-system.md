# design-system

Source SHA: `8c2c91931746a0469b2f7ad450c1f4945551f33c`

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
