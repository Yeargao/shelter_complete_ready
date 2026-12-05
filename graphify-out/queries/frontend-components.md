# frontend-components

Source SHA: `bfa49724ef336aaead53505858f089e3185119e3`

Matched 269 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- AnimalForm.tsx — `frontend/src/components/animals/AnimalForm.tsx:L1`
- AnimalForm() — `frontend/src/components/animals/AnimalForm.tsx:L22`
- update() — `frontend/src/components/animals/AnimalForm.tsx:L31`
- defaults — `frontend/src/components/animals/AnimalForm.tsx:L8`
- aiStatus.ts — `frontend/src/components/common/aiStatus.ts:L1`
- aiGuidance() — `frontend/src/components/common/aiStatus.ts:L20`
- guidance — `frontend/src/components/common/aiStatus.ts:L1`
- AmendmentCard.tsx — `frontend/src/components/common/AmendmentCard.tsx:L1`
- AmendmentCard() — `frontend/src/components/common/AmendmentCard.tsx:L5`
- AmendmentPhotos.tsx — `frontend/src/components/common/AmendmentPhotos.tsx:L1`
- AmendmentPhotos() — `frontend/src/components/common/AmendmentPhotos.tsx:L8`
- EvidencePhoto() — `frontend/src/components/common/AmendmentPhotos.tsx:L3`
- assignmentPresentation.ts — `frontend/src/components/common/assignmentPresentation.ts:L1`
- visibleAssignments() — `frontend/src/components/common/assignmentPresentation.ts:L3`
- CameraCapture.tsx — `frontend/src/components/common/CameraCapture.tsx:L1`
- CameraCapture() — `frontend/src/components/common/CameraCapture.tsx:L36`
- close() — `frontend/src/components/common/CameraCapture.tsx:L46`
- select() — `frontend/src/components/common/CameraCapture.tsx:L88`
- startCamera() — `frontend/src/components/common/CameraCapture.tsx:L61`
- stopTracks() — `frontend/src/components/common/CameraCapture.tsx:L45`
- takePhoto() — `frontend/src/components/common/CameraCapture.tsx:L76`
- cameraError() — `frontend/src/components/common/CameraCapture.tsx:L29`
- photoFile() — `frontend/src/components/common/CameraCapture.tsx:L23`
- preparePhoto() — `frontend/src/components/common/CameraCapture.tsx:L6`
- CarePhotoHistory.tsx — `frontend/src/components/common/CarePhotoHistory.tsx:L1`
- CarePhotoHistory() — `frontend/src/components/common/CarePhotoHistory.tsx:L13`
- Thumbnail() — `frontend/src/components/common/CarePhotoHistory.tsx:L5`
- chatPageContext.ts — `frontend/src/components/common/chatPageContext.ts:L1`
- PageContext — `frontend/src/components/common/chatPageContext.ts:L3`
- readChatPageContext() — `frontend/src/components/common/chatPageContext.ts:L16`
- useChatPageContext() — `frontend/src/components/common/chatPageContext.ts:L8`
- DailyTimeline.tsx — `frontend/src/components/common/DailyTimeline.tsx:L1`
- adjacentQuarterHourPairs() — `frontend/src/components/common/DailyTimeline.tsx:L14`
- DailyTimeline() — `frontend/src/components/common/DailyTimeline.tsx:L27`
- fmt() — `frontend/src/components/common/DailyTimeline.tsx:L9`

## Edges
- AnimalForm.tsx → AnimalForm() (contains; EXTRACTED)
- AnimalForm.tsx → defaults (contains; EXTRACTED)
- AnimalForm.tsx → CameraCapture.tsx (imports_from; EXTRACTED)
- AnimalForm.tsx → CameraCapture() (imports; EXTRACTED)
- AnimalForm() → update() (contains; EXTRACTED)
- AnimalForm() → CameraCapture() (calls; EXTRACTED)
- aiStatus.ts → aiGuidance() (contains; EXTRACTED)
- aiStatus.ts → guidance (contains; EXTRACTED)
- AmendmentCard.tsx → AmendmentCard() (contains; EXTRACTED)
- AmendmentPhotos.tsx → AmendmentPhotos() (contains; EXTRACTED)
- AmendmentPhotos.tsx → EvidencePhoto() (contains; EXTRACTED)
- AmendmentPhotos() → EvidencePhoto() (calls; EXTRACTED)
- assignmentPresentation.ts → visibleAssignments() (contains; EXTRACTED)
- CameraCapture.tsx → CameraCapture() (contains; EXTRACTED)
- CameraCapture.tsx → cameraError() (contains; EXTRACTED)
- CameraCapture.tsx → photoFile() (contains; EXTRACTED)
- CameraCapture.tsx → preparePhoto() (contains; EXTRACTED)
- CameraCapture() → close() (contains; EXTRACTED)
- CameraCapture() → select() (contains; EXTRACTED)
- CameraCapture() → startCamera() (contains; EXTRACTED)
- CameraCapture() → stopTracks() (contains; EXTRACTED)
- CameraCapture() → takePhoto() (contains; EXTRACTED)
- close() → stopTracks() (calls; EXTRACTED)
- select() → preparePhoto() (indirect_call; INFERRED)
- startCamera() → stopTracks() (calls; EXTRACTED)
- startCamera() → cameraError() (calls; EXTRACTED)
- takePhoto() → close() (calls; EXTRACTED)
- CarePhotoHistory.tsx → CarePhotoHistory() (contains; EXTRACTED)
- CarePhotoHistory.tsx → Thumbnail() (contains; EXTRACTED)
- CarePhotoHistory() → Thumbnail() (calls; EXTRACTED)
- chatPageContext.ts → PageContext (contains; EXTRACTED)
- chatPageContext.ts → readChatPageContext() (contains; EXTRACTED)
- chatPageContext.ts → useChatPageContext() (contains; EXTRACTED)
- DailyTimeline.tsx → adjacentQuarterHourPairs() (contains; EXTRACTED)
- DailyTimeline.tsx → DailyTimeline() (contains; EXTRACTED)
- DailyTimeline.tsx → fmt() (contains; EXTRACTED)
- DailyTimeline() → adjacentQuarterHourPairs() (calls; EXTRACTED)
- DailyTimeline() → fmt() (calls; EXTRACTED)
- AnimalForm.tsx → scheduleDates.ts (imports_from; EXTRACTED)
- AnimalForm.tsx → taipeiToday() (imports; EXTRACTED)

## Supplemental source locations (lexical leads, not graph edges)
- frontend/src/components/common/timelineLayout.ts — L4 (1 matches)
- frontend/src/components/animals/AnimalForm.tsx — L22 (1 matches)
- frontend/src/components/common/AmendmentCard.tsx — L5 (1 matches)
- frontend/src/components/common/AmendmentPhotos.tsx — L8 (1 matches)
- frontend/src/components/common/CameraCapture.tsx — L23, L36 (2 matches)
- frontend/src/components/common/CarePhotoHistory.tsx — L13 (1 matches)
- frontend/src/components/common/DailyTimeline.tsx — L10, L14, L27 (3 matches)
- frontend/src/components/common/Labels.tsx — L1, L2, L3, L4 (4 matches)
- frontend/src/components/common/LeaveEditor.tsx — L5, L11 (2 matches)
- frontend/src/components/common/LlmUsage.tsx — L16 (1 matches)
- frontend/src/components/common/NotificationCenter.tsx — L8 (1 matches)
- frontend/src/components/common/ResourceOverview.tsx — L6 (1 matches)
- frontend/src/components/common/ScheduleCalendar.tsx — L22, L24 (2 matches)
- frontend/src/components/common/ShelterChat.tsx — L81 (1 matches)
- frontend/src/components/common/SmartPanels.tsx — L31, L35, L44, L58 (6 matches)
- frontend/src/components/common/States.tsx — L1, L5, L10, L14 (5 matches)
- frontend/src/components/common/TaskPhotos.tsx — L18 (1 matches)
- frontend/src/components/common/TouchDragHandle.tsx — L8 (1 matches)
