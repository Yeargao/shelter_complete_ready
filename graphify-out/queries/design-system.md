# design-system

Source SHA: `86b465e712fb9740c4dd7ee27adf735c934eb41f`

Matched 8 nodes; showing 8 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- AmendmentCard.tsx — `frontend/src/components/common/AmendmentCard.tsx:L1`
- AmendmentCard() — `frontend/src/components/common/AmendmentCard.tsx:L5`
- ScheduleCard() — `frontend/src/components/common/ShelterChat.tsx:L37`
- button() — `frontend/src/components/common/SmartPanels.tsx:L23`
- TaskCard() — `frontend/src/pages/StaffHome.tsx:L31`
- Regularized Fisher-style diagonal feature weighting using training labels. — `tests/clip_independent_dogfacenet.py:L101`
- .test_novice_exact_buttons_and_followup() — `tests/test_care_workflow_dialogue.py:L195`
- .test_t02_safety_style_or_new_consumer_invalidates_proof() — `tests/test_document_governance.py:L121`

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
- ShelterChat.tsx → ScheduleCard() (contains; EXTRACTED)
- ScheduleCard() → count() (contains; EXTRACTED)
- ShelterChat() → ScheduleCard() (calls; EXTRACTED)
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
- TaskCard() → useModalIsolation() (calls; EXTRACTED)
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

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/components/common/DailyTimeline.css — L1, L2, L4, L5 (73 matches)
- frontend/src/components/common/ShelterChat.css — L1, L2, L3, L4 (25 matches)
- frontend/src/components/common/SmartPanels.css — L8, L9, L10, L12 (6 matches)
- frontend/src/index.css — L3, L5, L16, L20 (22 matches)
- frontend/src/mobile.css — L9, L10, L12, L13 (17 matches)
- frontend/src/pages/ResourceBoard.css — L3, L6, L8, L14 (50 matches)
- frontend/src/pages/StaffHome.css — L13, L15, L18, L20 (38 matches)
- frontend/src/ux.css — L2, L3, L4, L5 (25 matches)
- frontend/src/services/api.ts — L80 (1 matches)
- frontend/src/components/common/CameraCapture.tsx — L108, L112 (2 matches)
- frontend/src/components/common/SmartPanels.tsx — L33 (1 matches)
- frontend/src/pages/AnimalDetail.tsx — L29 (1 matches)
- frontend/src/pages/AnimalList.tsx — L17 (1 matches)
- frontend/src/pages/StaffHome.tsx — L137 (1 matches)
