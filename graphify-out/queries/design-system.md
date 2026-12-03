# design-system

Source SHA: `3bdfdf49d63031507517e5c5229d9622a59c1cf6`

Matched 5 nodes; showing 5 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- AmendmentCard.tsx — `frontend/src/components/common/AmendmentCard.tsx:L1`
- AmendmentCard() — `frontend/src/components/common/AmendmentCard.tsx:L5`
- button() — `frontend/src/components/common/SmartPanels.tsx:L23`
- TaskCard() — `frontend/src/pages/StaffHome.tsx:L30`
- .test_novice_exact_buttons_and_followup() — `tests/test_care_workflow_dialogue.py:L195`

## Edges
- AmendmentCard.tsx → AmendmentCard() (contains; EXTRACTED)
- AmendmentCard.tsx → taskPresentation.ts (imports_from; EXTRACTED)
- AmendmentCard.tsx → displayTaskLabel() (imports; EXTRACTED)
- AmendmentCard.tsx → reportText() (imports; EXTRACTED)
- AmendmentCard.tsx → taskTypePriority() (imports; EXTRACTED)
- AmendmentCard.tsx → frontend_src_pages_resourceboard (imports_from; EXTRACTED)
- AmendmentCard.tsx → api.ts (imports_from; EXTRACTED)
- AmendmentCard.tsx → AmendmentRequest (imports; EXTRACTED)
- AmendmentCard.tsx → react (imports_from; EXTRACTED)
- AmendmentCard() → displayTaskLabel() (calls; EXTRACTED)
- AmendmentCard() → reportText() (calls; EXTRACTED)
- AmendmentCard() → taskTypePriority() (calls; EXTRACTED)
- useActions() → button() (contains; EXTRACTED)
- button() → run() (calls; EXTRACTED)
- ResourcePage.tsx → AmendmentCard.tsx (imports_from; EXTRACTED)
- ResourcePage.tsx → AmendmentCard() (imports; EXTRACTED)
- AmendmentReviews() → AmendmentCard() (calls; EXTRACTED)
- StaffHome.tsx → AmendmentCard.tsx (imports_from; EXTRACTED)
- StaffHome.tsx → AmendmentCard() (imports; EXTRACTED)
- StaffHome.tsx → TaskCard() (contains; EXTRACTED)
- StaffHome() → AmendmentCard() (calls; EXTRACTED)
- StaffHome() → TaskCard() (calls; EXTRACTED)
- TaskCard() → CameraCapture() (calls; EXTRACTED)
- TaskCard() → photoFile() (calls; EXTRACTED)
- TaskCard() → taipeiToday() (calls; EXTRACTED)
- TaskCard() → useStored() (calls; EXTRACTED)
- TaskCard() → ErrorView() (calls; EXTRACTED)
- TaskCard() → TaskPhotos() (calls; EXTRACTED)
- TaskCard() → displayTaskLabel() (calls; EXTRACTED)
- TaskCard() → reportText() (calls; EXTRACTED)
- TaskCard() → encodePhoto() (indirect_call; INFERRED)
- TaskCard() → PhotoPreview() (calls; EXTRACTED)
- TaskCard() → addPhoto() (contains; EXTRACTED)
- TaskCard() → cancelReport() (contains; EXTRACTED)
- TaskCard() → needsNote() (contains; EXTRACTED)
- TaskCard() → openAmendment() (contains; EXTRACTED)
- TaskCard() → openReport() (contains; EXTRACTED)
- TaskCard() → refresh() (contains; EXTRACTED)
- TaskCard() → resetPhoto() (contains; EXTRACTED)
- CareDialogueTests → .test_novice_exact_buttons_and_followup() (method; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/components/common/DailyTimeline.css — L1, L2, L4, L5 (73 matches)
- frontend/src/components/common/ShelterChat.css — L1, L2, L3, L4 (20 matches)
- frontend/src/components/common/SmartPanels.css — L8, L9, L10, L12 (6 matches)
- frontend/src/index.css — L3, L5, L12, L16 (22 matches)
- frontend/src/mobile.css — L9, L10, L12, L13 (17 matches)
- frontend/src/pages/ResourceBoard.css — L3, L6, L8, L14 (40 matches)
- frontend/src/pages/StaffHome.css — L13, L15, L18, L20 (38 matches)
- frontend/src/ux.css — L2, L3, L4, L5 (25 matches)
- frontend/src/services/api.ts — L66 (1 matches)
- frontend/src/components/common/CameraCapture.tsx — L100, L104 (2 matches)
- frontend/src/components/common/SmartPanels.tsx — L33 (1 matches)
- frontend/src/pages/AnimalDetail.tsx — L28 (1 matches)
- frontend/src/pages/AnimalList.tsx — L17 (1 matches)
- frontend/src/pages/StaffHome.tsx — L133 (1 matches)
