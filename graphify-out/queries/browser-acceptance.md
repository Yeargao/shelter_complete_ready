# browser-acceptance

Source SHA: `7e12226d6fb478b2a5d28bad5f28579f7f20819c`

Matched 103 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- ShelterChat.tsx — `frontend/src/components/common/ShelterChat.tsx:L1`
- ShelterChat() — `frontend/src/components/common/ShelterChat.tsx:L77`
- test_chatbot_browser_acceptance.py — `tests/test_chatbot_browser_acceptance.py:L1`
- test_chatbot_visual_regression.py — `tests/test_chatbot_visual_regression.py:L1`
- agentRequest() — `frontend/src/components/common/ShelterChat.tsx:L73`
- AnimalAction — `frontend/src/components/common/ShelterChat.tsx:L25`
- managerQuestions — `frontend/src/components/common/ShelterChat.tsx:L13`
- newId() — `frontend/src/components/common/ShelterChat.tsx:L28`
- origins — `frontend/src/components/common/ShelterChat.tsx:L23`
- ScheduleCard() — `frontend/src/components/common/ShelterChat.tsx:L37`
- count() — `frontend/src/components/common/ShelterChat.tsx:L47`
- scheduleReasons — `frontend/src/components/common/ShelterChat.tsx:L29`
- bottom() — `frontend/src/components/common/ShelterChat.tsx:L120`
- cancelSchedule() — `frontend/src/components/common/ShelterChat.tsx:L194`
- clearConversation() — `frontend/src/components/common/ShelterChat.tsx:L208`
- confirm() — `frontend/src/components/common/ShelterChat.tsx:L167`
- dismissClear() — `frontend/src/components/common/ShelterChat.tsx:L119`
- fillPrompt() — `frontend/src/components/common/ShelterChat.tsx:L123`
- restoreQuestion() — `frontend/src/components/common/ShelterChat.tsx:L121`
- send() — `frontend/src/components/common/ShelterChat.tsx:L145`
- stop() — `frontend/src/components/common/ShelterChat.tsx:L125`
- syncStatuses() — `frontend/src/components/common/ShelterChat.tsx:L132`
- staffQuestions — `frontend/src/components/common/ShelterChat.tsx:L18`
- StaffReport — `frontend/src/components/common/ShelterChat.tsx:L26`
- Turn — `frontend/src/components/common/ShelterChat.tsx:L27`
- ChatbotBrowserAcceptance — `tests/test_chatbot_browser_acceptance.py:L26`
- .amendment_form() — `tests/test_chatbot_browser_acceptance.py:L700`
- .api() — `tests/test_chatbot_browser_acceptance.py:L126`
- .apply_draft() — `tests/test_chatbot_browser_acceptance.py:L141`
- .assert_p17_reflow() — `tests/test_chatbot_browser_acceptance.py:L155`
- .clean_business_fixture() — `tests/test_chatbot_browser_acceptance.py:L94`
- .make_draft() — `tests/test_chatbot_browser_acceptance.py:L133`
- .manager_amendment() — `tests/test_chatbot_browser_acceptance.py:L728`
- .page() — `tests/test_chatbot_browser_acceptance.py:L109`
- .place_from_pool() — `tests/test_chatbot_browser_acceptance.py:L406`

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
