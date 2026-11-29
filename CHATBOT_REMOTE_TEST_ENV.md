# Chatbot isolated GitHub Actions development environment

Development and test commits stay on the draft PR branch. Existing regression
workflows remain unchanged. The new browser job runs on an ephemeral Ubuntu
runner, initializes a fresh synthetic SQLite database using production migrations,
starts FastAPI and Vite on loopback, disables Gemini, and checks browser actions
against the database. No deployment commands or production credentials are used.

The browser acceptance is a smoke test, not the complete 189-family acceptance.
Real Gemini, baseline-vs-hybrid evaluation, full browser workflows and visual
comparison still need implementation and execution. A successful smoke job does
not authorize merging. Keep PR #4 draft until all release requirements pass.

GitHub Actions may coexist with separately configured Vercel/Render preview
integrations; this workflow itself never deploys or contacts those services.
