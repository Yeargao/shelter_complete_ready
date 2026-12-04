# browser-acceptance

Source SHA: `b2da09c1f56e6784b72d9ee0555935d794f1bf04`

Matched 117 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- ShelterChat.tsx — `frontend/src/components/common/ShelterChat.tsx:L1`
- ShelterChat() — `frontend/src/components/common/ShelterChat.tsx:L79`
- test_chatbot_browser_acceptance.py — `tests/test_chatbot_browser_acceptance.py:L1`
- test_chatbot_visual_regression.py — `tests/test_chatbot_visual_regression.py:L1`
- agentRequest() — `frontend/src/components/common/ShelterChat.tsx:L75`
- AnimalAction — `frontend/src/components/common/ShelterChat.tsx:L25`
- managerQuestions — `frontend/src/components/common/ShelterChat.tsx:L13`
- newId() — `frontend/src/components/common/ShelterChat.tsx:L28`
- origins — `frontend/src/components/common/ShelterChat.tsx:L23`
- ScheduleCard() — `frontend/src/components/common/ShelterChat.tsx:L37`
- count() — `frontend/src/components/common/ShelterChat.tsx:L47`
- scheduleReasons — `frontend/src/components/common/ShelterChat.tsx:L29`
- bottom() — `frontend/src/components/common/ShelterChat.tsx:L122`
- cancelSchedule() — `frontend/src/components/common/ShelterChat.tsx:L196`
- clearConversation() — `frontend/src/components/common/ShelterChat.tsx:L210`
- confirm() — `frontend/src/components/common/ShelterChat.tsx:L169`
- dismissClear() — `frontend/src/components/common/ShelterChat.tsx:L121`
- fillPrompt() — `frontend/src/components/common/ShelterChat.tsx:L125`
- restoreQuestion() — `frontend/src/components/common/ShelterChat.tsx:L123`
- send() — `frontend/src/components/common/ShelterChat.tsx:L147`
- stop() — `frontend/src/components/common/ShelterChat.tsx:L127`
- syncStatuses() — `frontend/src/components/common/ShelterChat.tsx:L134`
- staffQuestions — `frontend/src/components/common/ShelterChat.tsx:L18`
- StaffReport — `frontend/src/components/common/ShelterChat.tsx:L26`
- Turn — `frontend/src/components/common/ShelterChat.tsx:L27`
- ChatbotBrowserAcceptance — `tests/test_chatbot_browser_acceptance.py:L26`
- .amendment_form() — `tests/test_chatbot_browser_acceptance.py:L731`
- .api() — `tests/test_chatbot_browser_acceptance.py:L128`
- .apply_draft() — `tests/test_chatbot_browser_acceptance.py:L143`
- .assert_p17_reflow() — `tests/test_chatbot_browser_acceptance.py:L157`
- .clean_business_fixture() — `tests/test_chatbot_browser_acceptance.py:L94`
- .make_draft() — `tests/test_chatbot_browser_acceptance.py:L135`
- .manager_amendment() — `tests/test_chatbot_browser_acceptance.py:L759`
- .page() — `tests/test_chatbot_browser_acceptance.py:L111`
- .place_from_pool() — `tests/test_chatbot_browser_acceptance.py:L437`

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
- ChatbotBrowserAcceptance → .assert_p17_reflow() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .clean_business_fixture() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .make_draft() (method; EXTRACTED)
