# browser-acceptance

Source SHA: `8c2c91931746a0469b2f7ad450c1f4945551f33c`

Matched 58 nodes; showing 35 nodes and up to 40 adjacent edges.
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
- confirm() — `frontend/src/components/common/ShelterChat.tsx:L95`
- send() — `frontend/src/components/common/ShelterChat.tsx:L74`
- stop() — `frontend/src/components/common/ShelterChat.tsx:L55`
- syncStatuses() — `frontend/src/components/common/ShelterChat.tsx:L61`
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
- .reversal() — `tests/test_chatbot_browser_acceptance.py:L269`
- on_dialog() — `tests/test_chatbot_browser_acceptance.py:L286`
- .setUp() — `tests/test_chatbot_browser_acceptance.py:L25`
- decide() — `tests/test_chatbot_browser_acceptance.py:L77`
- login() — `tests/test_chatbot_browser_acceptance.py:L57`
- reports() — `tests/test_chatbot_browser_acceptance.py:L53`
- send() — `tests/test_chatbot_browser_acceptance.py:L65`
- .test_correction_restores_clinical_state() — `tests/test_chatbot_browser_acceptance.py:L363`
- .test_e2e_01_manager_login_and_authorization() — `tests/test_chatbot_browser_acceptance.py:L153`
- .test_e2e_02_caregiver_login_and_authorization() — `tests/test_chatbot_browser_acceptance.py:L158`
- .test_e2e_03_open_chat_with_page_context() — `tests/test_chatbot_browser_acceptance.py:L163`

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
- ShelterChat() → agentRequest() (calls; EXTRACTED)
- ShelterChat() → newId() (calls; EXTRACTED)
- ShelterChat() → confirm() (contains; EXTRACTED)
- ShelterChat() → send() (contains; EXTRACTED)
- ShelterChat() → stop() (contains; EXTRACTED)
- ShelterChat() → syncStatuses() (contains; EXTRACTED)
- confirm() → syncStatuses() (calls; EXTRACTED)
- send() → newId() (calls; EXTRACTED)
- send() → syncStatuses() (calls; EXTRACTED)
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
- ChatbotBrowserAcceptance → .test_e2e_01_manager_login_and_authorization() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .test_e2e_02_caregiver_login_and_authorization() (method; EXTRACTED)
- ChatbotBrowserAcceptance → .test_e2e_03_open_chat_with_page_context() (method; EXTRACTED)
- .apply_draft() → .make_draft() (calls; EXTRACTED)
- .apply_draft() → decide() (calls; EXTRACTED)
- .apply_draft() → reports() (calls; EXTRACTED)
- .make_draft() → send() (calls; EXTRACTED)
- .page() → login() (calls; EXTRACTED)
- .place_from_pool() → .query_db() (calls; EXTRACTED)
- .reversal() → .apply_draft() (calls; EXTRACTED)
- .reversal() → on_dialog() (indirect_call; INFERRED)
