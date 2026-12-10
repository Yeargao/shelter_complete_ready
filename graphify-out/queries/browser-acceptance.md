# browser-acceptance

Source SHA: `eb511511a94f5172495d20b7950e63d1db3cc78a`

Matched 116 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- ShelterChat.tsx — `frontend/src/components/common/ShelterChat.tsx:L1`
- ShelterChat() — `frontend/src/components/common/ShelterChat.tsx:L83`
- test_chatbot_browser_acceptance.py — `tests/test_chatbot_browser_acceptance.py:L1`
- test_chatbot_visual_regression.py — `tests/test_chatbot_visual_regression.py:L1`
- agentRequest() — `frontend/src/components/common/ShelterChat.tsx:L79`
- AnimalAction — `frontend/src/components/common/ShelterChat.tsx:L27`
- managerQuestions — `frontend/src/components/common/ShelterChat.tsx:L15`
- newId() — `frontend/src/components/common/ShelterChat.tsx:L30`
- origins — `frontend/src/components/common/ShelterChat.tsx:L25`
- ScheduleCard() — `frontend/src/components/common/ShelterChat.tsx:L39`
- count() — `frontend/src/components/common/ShelterChat.tsx:L50`
- scheduleReasons — `frontend/src/components/common/ShelterChat.tsx:L31`
- bottom() — `frontend/src/components/common/ShelterChat.tsx:L128`
- cancelSchedule() — `frontend/src/components/common/ShelterChat.tsx:L202`
- clearConversation() — `frontend/src/components/common/ShelterChat.tsx:L216`
- confirm() — `frontend/src/components/common/ShelterChat.tsx:L175`
- dismissClear() — `frontend/src/components/common/ShelterChat.tsx:L127`
- fillPrompt() — `frontend/src/components/common/ShelterChat.tsx:L131`
- restoreQuestion() — `frontend/src/components/common/ShelterChat.tsx:L129`
- send() — `frontend/src/components/common/ShelterChat.tsx:L153`
- stop() — `frontend/src/components/common/ShelterChat.tsx:L133`
- syncStatuses() — `frontend/src/components/common/ShelterChat.tsx:L140`
- staffQuestions — `frontend/src/components/common/ShelterChat.tsx:L20`
- StaffReport — `frontend/src/components/common/ShelterChat.tsx:L28`
- Turn — `frontend/src/components/common/ShelterChat.tsx:L29`
- ChatbotBrowserAcceptance — `tests/test_chatbot_browser_acceptance.py:L26`
- .amendment_form() — `tests/test_chatbot_browser_acceptance.py:L1019`
- .api() — `tests/test_chatbot_browser_acceptance.py:L132`
- .apply_draft() — `tests/test_chatbot_browser_acceptance.py:L147`
- .assert_centered_editor() — `tests/test_chatbot_browser_acceptance.py:L1490`
- .assert_p17_reflow() — `tests/test_chatbot_browser_acceptance.py:L161`
- .clean_business_fixture() — `tests/test_chatbot_browser_acceptance.py:L98`
- .make_draft() — `tests/test_chatbot_browser_acceptance.py:L139`
- .manager_amendment() — `tests/test_chatbot_browser_acceptance.py:L1047`
- .page() — `tests/test_chatbot_browser_acceptance.py:L115`

## Edges
- ShelterChat.tsx → agentRequest() (contains; EXTRACTED)
- ShelterChat.tsx → AnimalAction (contains; EXTRACTED)
- ShelterChat.tsx → managerQuestions (contains; EXTRACTED)
- ShelterChat.tsx → newId() (contains; EXTRACTED)
- ShelterChat.tsx → origins (contains; EXTRACTED)
- ShelterChat.tsx → ScheduleCard() (contains; EXTRACTED)
- ShelterChat.tsx → scheduleReasons (contains; EXTRACTED)
- ShelterChat.tsx → ShelterChat() (contains; EXTRACTED)
- ShelterChat.tsx → staffQuestions (contains; EXTRACTED)
- ShelterChat.tsx → StaffReport (contains; EXTRACTED)
- ShelterChat.tsx → Turn (contains; EXTRACTED)
- ScheduleCard() → count() (contains; EXTRACTED)
- ShelterChat() → newId() (calls; EXTRACTED)
- ShelterChat() → ScheduleCard() (calls; EXTRACTED)
- ShelterChat() → bottom() (contains; EXTRACTED)
- ShelterChat() → cancelSchedule() (contains; EXTRACTED)
- ShelterChat() → clearConversation() (contains; EXTRACTED)
- ShelterChat() → confirm() (contains; EXTRACTED)
- ShelterChat() → dismissClear() (contains; EXTRACTED)
- ShelterChat() → fillPrompt() (contains; EXTRACTED)
- ShelterChat() → restoreQuestion() (contains; EXTRACTED)
- ShelterChat() → send() (contains; EXTRACTED)
- ShelterChat() → stop() (contains; EXTRACTED)
- ShelterChat() → syncStatuses() (contains; EXTRACTED)
- clearConversation() → agentRequest() (calls; EXTRACTED)
- clearConversation() → newId() (calls; EXTRACTED)
- clearConversation() → bottom() (calls; EXTRACTED)
- confirm() → syncStatuses() (calls; EXTRACTED)
- send() → newId() (calls; EXTRACTED)
- send() → bottom() (calls; EXTRACTED)
- send() → restoreQuestion() (calls; EXTRACTED)
- send() → syncStatuses() (calls; EXTRACTED)
- stop() → restoreQuestion() (calls; EXTRACTED)
- test_chatbot_browser_acceptance.py → ChatbotBrowserAcceptance (contains; EXTRACTED)
- ChatbotBrowserAcceptance → .amendment_form() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .api() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .apply_draft() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .assert_centered_editor() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .assert_p17_reflow() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .clean_business_fixture() (method; EXTRACTED)
