# browser-acceptance

Source SHA: `29ef33ee84fae08412fb84cf78888db6e48aebe9`

Matched 67 nodes; showing 35 nodes and up to 40 adjacent edges.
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
- clearConversation() — `frontend/src/components/common/ShelterChat.tsx:L130`
- confirm() — `frontend/src/components/common/ShelterChat.tsx:L103`
- restoreQuestion() — `frontend/src/components/common/ShelterChat.tsx:L59`
- send() — `frontend/src/components/common/ShelterChat.tsx:L82`
- stop() — `frontend/src/components/common/ShelterChat.tsx:L62`
- syncStatuses() — `frontend/src/components/common/ShelterChat.tsx:L69`
- staffQuestions — `frontend/src/components/common/ShelterChat.tsx:L18`
- StaffReport — `frontend/src/components/common/ShelterChat.tsx:L26`
- Turn — `frontend/src/components/common/ShelterChat.tsx:L27`
- ChatbotBrowserAcceptance — `tests/test_chatbot_browser_acceptance.py:L24`
- .api() — `tests/test_chatbot_browser_acceptance.py:L124`
- .apply_draft() — `tests/test_chatbot_browser_acceptance.py:L139`
- .clean_business_fixture() — `tests/test_chatbot_browser_acceptance.py:L92`
- .make_draft() — `tests/test_chatbot_browser_acceptance.py:L131`
- .page() — `tests/test_chatbot_browser_acceptance.py:L107`
- .place_from_pool() — `tests/test_chatbot_browser_acceptance.py:L212`
- .query_db() — `tests/test_chatbot_browser_acceptance.py:L120`
- .reversal() — `tests/test_chatbot_browser_acceptance.py:L406`
- on_dialog() — `tests/test_chatbot_browser_acceptance.py:L423`
- .setUp() — `tests/test_chatbot_browser_acceptance.py:L25`
- decide() — `tests/test_chatbot_browser_acceptance.py:L77`
- login() — `tests/test_chatbot_browser_acceptance.py:L57`
- reports() — `tests/test_chatbot_browser_acceptance.py:L53`
- send() — `tests/test_chatbot_browser_acceptance.py:L65`
- .test_correction_restores_clinical_state() — `tests/test_chatbot_browser_acceptance.py:L500`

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
- ChatbotBrowserAcceptance → .api() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .apply_draft() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .clean_business_fixture() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .make_draft() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .page() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .place_from_pool() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .query_db() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .reversal() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .setUp() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .test_correction_restores_clinical_state() (method; EXTRACTED)
- .apply_draft() → .make_draft() (calls; EXTRACTED)
- .apply_draft() → decide() (calls; EXTRACTED)
- .apply_draft() → reports() (calls; EXTRACTED)
