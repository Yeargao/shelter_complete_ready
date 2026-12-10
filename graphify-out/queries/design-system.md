# design-system

Source SHA: `0a42f1229c32492ab167f62797dad52682498158`

Matched 13 nodes; showing 13 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- AmendmentCard.tsx — `frontend/src/components/common/AmendmentCard.tsx:L1`
- AmendmentCard() — `frontend/src/components/common/AmendmentCard.tsx:L5`
- .discard() — `backend/adoption_snapshot.py:L140`
- .discard_obsolete_recovery() — `backend/resource_worker_queue.py:L111`
- ScheduleCard() — `frontend/src/components/common/ShelterChat.tsx:L39`
- button() — `frontend/src/components/common/SmartPanels.tsx:L23`
- CapabilityCard() — `frontend/src/pages/AgentEvaluation.tsx:L109`
- OverviewCard() — `frontend/src/pages/Dashboard.tsx:L8`
- TaskCard() — `frontend/src/pages/StaffHome.tsx:L31`
- Regularized Fisher-style diagonal feature weighting using training labels. — `tests/clip_independent_dogfacenet.py:L101`
- .test_discard_only_owner() — `tests/test_adoption_snapshot.py:L64`
- .test_novice_exact_buttons_and_followup() — `tests/test_care_workflow_dialogue.py:L195`
- .test_t02_safety_style_or_new_consumer_invalidates_proof() — `tests/test_document_governance.py:L121`

## Edges
- AmendmentCard.tsx → AmendmentCard() (contains; EXTRACTED)
- SnapshotStore → .discard() (method; EXTRACTED)
- .discard() → ._drop() (calls; EXTRACTED)
- DurableWorkerQueue → .discard_obsolete_recovery() (method; EXTRACTED)
- .discard_obsolete_recovery() → .transaction() (calls; EXTRACTED)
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
- AgentEvaluation.tsx → CapabilityCard() (contains; EXTRACTED)
- GuideCapabilities() → CapabilityCard() (calls; EXTRACTED)
- Dashboard.tsx → OverviewCard() (contains; EXTRACTED)
- Dashboard() → OverviewCard() (calls; EXTRACTED)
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

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/approved-layout.css — L2, L3, L13, L15 (144 matches)
- frontend/src/components/common/DailyTimeline.css — L1, L2, L4, L5 (73 matches)
- frontend/src/components/common/ShelterChat.css — L1, L2, L3, L4 (28 matches)
- frontend/src/components/common/SmartPanels.css — L8, L9, L10, L12 (6 matches)
- frontend/src/index.css — L3, L5, L16, L20 (118 matches)
- frontend/src/mobile.css — L9, L10, L12, L13 (18 matches)
- frontend/src/pages/AgentEvaluation.css — L5, L12, L16, L17 (31 matches)
- frontend/src/pages/ResourceBoard.css — L3, L6, L8, L14 (48 matches)
- frontend/src/pages/StaffHome.css — L13, L15, L18, L20 (22 matches)
- frontend/src/ux.css — L2, L3, L4, L5 (27 matches)
- frontend/src/services/api.ts — L81 (1 matches)
- frontend/src/components/common/CameraCapture.tsx — L109, L113 (2 matches)
- frontend/src/components/common/SmartPanels.tsx — L33 (1 matches)
- frontend/src/pages/AnimalDetail.tsx — L28 (1 matches)
- frontend/src/pages/AnimalList.tsx — L21 (1 matches)
- frontend/src/pages/StaffHome.tsx — L137 (1 matches)
