# browser-acceptance

Source SHA: `c710c918b56f46b05f8d909e3adca15bd1d4bfcb`

Matched 72 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- ShelterChat.tsx — `frontend/src/components/common/ShelterChat.tsx:L1`
- ShelterChat() — `frontend/src/components/common/ShelterChat.tsx:L33`
- test_chatbot_browser_acceptance.py — `tests/test_chatbot_browser_acceptance.py:L1`
- test_chatbot_visual_regression.py — `tests/test_chatbot_visual_regression.py:L1`
- agentRequest() — `frontend/src/components/common/ShelterChat.tsx:L29`
- AnimalAction — `frontend/src/components/common/ShelterChat.tsx:L25`
- managerQuestions — `frontend/src/components/common/ShelterChat.tsx:L13`
- newId() — `frontend/src/components/common/ShelterChat.tsx:L28`
- origins — `frontend/src/components/common/ShelterChat.tsx:L23`
- bottom() — `frontend/src/components/common/ShelterChat.tsx:L58`
- clearConversation() — `frontend/src/components/common/ShelterChat.tsx:L131`
- confirm() — `frontend/src/components/common/ShelterChat.tsx:L104`
- restoreQuestion() — `frontend/src/components/common/ShelterChat.tsx:L59`
- send() — `frontend/src/components/common/ShelterChat.tsx:L82`
- stop() — `frontend/src/components/common/ShelterChat.tsx:L62`
- syncStatuses() — `frontend/src/components/common/ShelterChat.tsx:L69`
- staffQuestions — `frontend/src/components/common/ShelterChat.tsx:L18`
- StaffReport — `frontend/src/components/common/ShelterChat.tsx:L26`
- Turn — `frontend/src/components/common/ShelterChat.tsx:L27`
- ChatbotBrowserAcceptance — `tests/test_chatbot_browser_acceptance.py:L26`
- .amendment_form() — `tests/test_chatbot_browser_acceptance.py:L408`
- .api() — `tests/test_chatbot_browser_acceptance.py:L126`
- .apply_draft() — `tests/test_chatbot_browser_acceptance.py:L141`
- .clean_business_fixture() — `tests/test_chatbot_browser_acceptance.py:L94`
- .make_draft() — `tests/test_chatbot_browser_acceptance.py:L133`
- .manager_amendment() — `tests/test_chatbot_browser_acceptance.py:L436`
- .page() — `tests/test_chatbot_browser_acceptance.py:L109`
- .place_from_pool() — `tests/test_chatbot_browser_acceptance.py:L214`
- .query_db() — `tests/test_chatbot_browser_acceptance.py:L122`
- .setUp() — `tests/test_chatbot_browser_acceptance.py:L27`
- decide() — `tests/test_chatbot_browser_acceptance.py:L79`
- login() — `tests/test_chatbot_browser_acceptance.py:L59`
- reports() — `tests/test_chatbot_browser_acceptance.py:L55`
- send() — `tests/test_chatbot_browser_acceptance.py:L67`
- .submit_amendment_ui() — `tests/test_chatbot_browser_acceptance.py:L423`

## Edges
- ShelterChat.tsx → agentRequest() (contains; EXTRACTED)
- ShelterChat.tsx → AnimalAction (contains; EXTRACTED)
- ShelterChat.tsx → managerQuestions (contains; EXTRACTED)
- ShelterChat.tsx → newId() (contains; EXTRACTED)
- ShelterChat.tsx → origins (contains; EXTRACTED)
- ShelterChat.tsx → ShelterChat() (contains; EXTRACTED)
- ShelterChat.tsx → staffQuestions (contains; EXTRACTED)
- ShelterChat.tsx → StaffReport (contains; EXTRACTED)
- ShelterChat.tsx → Turn (contains; EXTRACTED)
- ShelterChat() → newId() (calls; EXTRACTED)
- ShelterChat() → bottom() (contains; EXTRACTED)
- ShelterChat() → clearConversation() (contains; EXTRACTED)
- ShelterChat() → confirm() (contains; EXTRACTED)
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
- ChatbotBrowserAcceptance → .clean_business_fixture() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .make_draft() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .manager_amendment() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .page() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .place_from_pool() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .query_db() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .setUp() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .submit_amendment_ui() (method; EXTRACTED)
- .amendment_form() → .apply_draft() (calls; EXTRACTED)
- .apply_draft() → .make_draft() (calls; EXTRACTED)
