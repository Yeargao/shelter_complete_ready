# Vercel deployment: native Git integration (main only)

## Active policy (2026-11-30)
Owner requested restoration of native GitHub automatic deployments without a personal Vercel API token. Both root and frontend vercel.json use the identical `git.deploymentEnabled` object with `"**": false` and `"main": true`. The glob covers slash-separated branch names; Vercel documents that at least one matching true rule enables deployment. Existing install/build/output settings and API/health rewrites remain unchanged. The Vercel project must remain connected to this repository with production branch main.

Develop and run remote CI on a development branch; push only the tested revision to main. Native integration may start building as soon as main changes: it does not wait for all ten Actions workflows, and provider quota, duplicate-runtime filtering and previous API cooldown rules are no longer enforced by the repository. Use a single tested main push to minimize deployments. Render backend is separate.

The workflow named Vercel deployment gate is retained as read-only plan, contract tests, frontend build/test and optional historical CI verification. It has no Vercel secrets or deploy job. Its legacy Python release command remains fail-closed when native Git deployment is enabled. No credentials needed for native integration. Old dispatches must not be retried. Confirm Vercel deployment status for the exact main SHA in GitHub checks and the Vercel dashboard; a successful CI run alone is not a release receipt.

Official reference: [Vercel Git configuration](https://vercel.com/docs/project-configuration/git-configuration). “If a branch matches multiple rules and at least one rule is `true`, a deployment will occur.”

## PR #24 dual-model release prerequisites (2026-12-05)

2026-12-05 23:31: tested source 6a1f9de72106fea4d7a6529961d9df10098edf73 passed 17/17 workflows. Run 47535990602 achieved 512 MiB hard limit/no swap, 364.016 MiB peak including deliberate ballast, 0 OOM, original model parity and full dual-model E2E; actual 0.1 CPU alternating requests succeeded. See TEST_EVIDENCE and CARE_WORKFLOW_GUIDE. Supersedes previous RAM estimate and temporary persistence blocker for isolated scope only. No change to existing Render or Vercel configuration; no production activation or merge. Public checkpoint/model rights and real provider validation remain mandatory. Use the opt-in single-worker runtime without PyTorch, not the former full native cache.

2026-12-05 23:10 owner explicitly waives persistent storage for disposable demo only; prior durability requirement below is historical for this scope. No paid service changes. Capacity must be established via 512 MiB hard-limit/no-swap test, dynamic batch sizing, admission and eviction with original model fidelity, then actual provider verification. Public model rights and exact-CI gates remain. Do not touch the original production data.

The original operational deployment remains at main 873d8343da474c24ca4aee100425b1e5b371520c, Vercel READY and Render live as read at 22:35–22:49 Asia/Taipei. The current Render production service uses Free compute, autoDeploy main and only backend/requirements.txt; do not switch its database or modify settings. Free 512 MB cannot be certified for the measured 697.9 MiB local model-only peak and does not persist local SQLite across restarts. A paid persistent-disk service (single worker) or separately designed durable external database needs owner cost authorization and capacity testing. Preserve original production data via verified backup and separate database/service; no in-place replacement. BIFOR external weights and XGBoost public deployment rights remain unresolved; see THIRD_PARTY_NOTICES.md. A successful isolated native acceptance is not a release clearance. Do not merge or deploy PR #24 before all gates, license, durability and exact-revision provider validation conditions are met.

## Historical API deployment design (retired; do not follow commands below)
# CI/CD Deployment Gate — Vercel production

## Scope and purpose
Vercel hosts the Vite frontend. Both root and frontend vercel.json preserve build/rewrites and set git.deploymentEnabled=false. This prevents ordinary Git integration deployments, including previews and generated commits. Render backend has its own deployment lifecycle; this gate never changes Render, production data, or LLM settings. This gate controls production releases, not formal N2/N3/NF research acceptance. Existing Graphify and document consistency workflows are not weakened or replaced.

| Change | Existing CI | Vercel |
|---|---|---|
| Development / PR | Existing workflows + gate tests | Never by this gate |
| Markdown, documentation registry/receipts, graphify-out | Existing checks as configured | No automatic deployment |
| Test-only / workflow-only / scripts-only | Existing checks as configured | No automatic deployment |
| Backend/model-only | Existing backend checks; Render separately | No Vercel deployment |
| Actual frontend assets, sources, lockfile, config or proxy change on main | Gate tests + frontend build/test + matching prior ten workflow successes | Eligible for one production request |
| Gate installation (git.deploymentEnabled only) | Gate tests/build/evidence | No automatic deployment |
| Missed/failed production release | Explicit workflow_dispatch after cooldown and evidence | Only if enabled, not duplicate |

Classify committed trees, including additions/removals, file modes and Git blob IDs, not commit message or path diff truncation. Unknown shared paths are conservatively runtime-relevant; known non-runtime directories follow the current Vite build contract. Only git.deploymentEnabled is normalized out of Vercel configs. The evidence fingerprint covers executable code, tests and existing workflow configs; documentation/graph outputs and the separately tested gate machinery are excluded. Find a matching ancestor among at most 40 commits or require explicitly supplied full tested SHA. Query actual GitHub workflow runs by SHA, path, latest run ID, repository and completed/success; all ten existing workflows required. A matching draft-phase CI success is evidence of the executed tests only, not final research review; no original formal acceptance gate is changed.

## Activation (one-time, owner action)
No account credentials are committed. The workflow is fail-closed until repository variable VERCEL_DEPLOY_ENABLED=true. Create a GitHub Actions production environment (restrict deployment branches to main, add reviewers if available). Configure VERCEL_TOKEN, VERCEL_PROJECT_ID and VERCEL_ORG_ID as Actions secrets (repository or production environment). Obtain IDs from Vercel project settings or the locally linked .vercel/project.json; use the correct shelter-complete-ready project and account/team; do not commit token or .vercel folder. Set the repository variable VERCEL_DEPLOY_ENABLED to true only after the existing rate limit has expired and credentials are installed. Optional repository variable VERCEL_MAX_DAILY_RELEASES defaults to 5, allowed 1–10; project-level rolling 24-hour production attempts, not account-wide provider quota. Verify other Vercel projects/hooks/automation separately. Do not enable legacy Git automatic deployments in either config.

Production job runs only on main in this repository, with protected environment and serialized concurrency. A fresh build and Vitest run must pass; evidence validation happens before provider calls. Validate linked project name/ID, repo ID, branch main and expected root; check current main again before the sole POST. Query existing production deployments; skip same current runtime fingerprint, block ongoing/unassigned latest deployments, require manual retry with >=24h cooldown on failed matching input, use dashboard rollback for old successful input. A recent matching Vercel rate-limit GitHub status also blocks for 24 hours. Do not retry 429/network/ambiguous errors automatically. Record deployment ID before polling, require READY and production alias assigned before success. If status unknown, inspect dashboard before retry. External deployments, account quota, cancellations and network failure cannot be completely controlled by this repository; do not assert absolute exactly-once across external actors.

## Recovery / commands
Dry run from GitHub Actions (no Vercel request):
```powershell
gh workflow run deployment-gate.yml --ref main -f deploy=false -f tested_sha=76621233a4ad275b957e8585fbbbc5c7134a7236
gh run list --workflow deployment-gate.yml --limit 5
```
The explicit SHA above is the last verified N3 source, only valid while evidence fingerprint still matches; future releases select matching ancestry automatically or specify a new tested SHA.

After configuring credentials and enable variable, after rate limit expires, request the previously missed release:
```powershell
gh workflow run deployment-gate.yml --ref main -f deploy=true -f retry_failed=true -f tested_sha=76621233a4ad275b957e8585fbbbc5c7134a7236
```
Do not repeatedly run it on failure. Review the plan/evidence/receipt artifacts and Vercel project dashboard. No empty commits. An eligible automatic main push uses the same gate; if evidence missing, complete the existing workflows on a matching ancestor (improve branch) before manual dispatch. Dry run without tested_sha just classifies files and executes contract tests, not proof of deployability.

Local read-only verification:
```powershell
python -m unittest discover -s tests -p test_deployment_gate.py -v
$head = git rev-parse HEAD
$base = git rev-parse HEAD~1
python scripts/deployment_gate.py plan --base $base --head $head --output deploy-plan.json
```
No paid/production provider call in contract tests. Live provider credentials and actual deployment require separate verification. New release receipts in Actions artifacts may expire; retain necessary sanitized release metadata and status in TEST_EVIDENCE.md. No secret values in logs/artifacts.

## Official references
- [Vercel Git configuration](https://vercel.com/docs/project-configuration/git-configuration): "To turn off automatic deployments for all branches, set the property value to false."
- [Vercel Create a new deployment](https://vercel.com/docs/rest-api/deployments/create-a-new-deployment): "Poll readyState to track build progress." Uses explicit gitSource SHA and production target.
- [Vercel List deployments](https://vercel.com/docs/rest-api/deployments/list-deployments): read-only production history.

## 2026-11-30 deployment evidence repair (candidate)

All ten evidence workflows now subscribe to evidence-relevant changes on main and main-targeted PRs, including workflow edits, to avoid an incomplete suite caused by mismatched path filters. Documentation-only and generated-index-only changes avoid redundant functional CI. The document consistency workflow on main checks ordinary consistency, not final research acceptance; the existing strict final check on non-draft PRs remains unchanged. A manual release can explicitly select `mode=production` or `deploy=true`; default is still dry-run. Requested production without the enable variable fails with an explicit error. All production requests require a successful matching-CI evidence job before the provider job, and the provider script verifies evidence again. No quota, credential, ancestry, duplicate, or provider readiness protection removed. Candidate CI and provider status not yet verified.

### 2026-12-06 — owner narrows online release to XGBoost only
- Owner explicitly requests remove BIFOR from current deployment scope and bring XGBoost online. Preserve archived BIFOR code/tests and original 162 records; no BIFOR routes mounted in ADOPTION_ONLY_MODE except disabled compatibility status (frontend normal intake), no weights, no embeddings, no model re-training. Reuse already licensed CC BY source-only artifact 15937163661 from run 47532224685: 80 source labels, 240 original crop photos, synthetic care, no vector/checkpoint. Materialize audited small seed on existing development branch with source hashes, per-photo digest and attribution, then validate exact new PR and isolated DB auto-provision. Dedicated adoption-only-demo-*.sqlite3 path, fail closed on incompatible DB, no overwrite, no fallback to original DB. Existing XGBoost model-only archive and screening/ranking reused; retain low-memory runtime, one worker, bounded batches and process eviction. Public display is noncommercial academic synthetic demo only; not live clinical eligibility. Current Render build updated by owner, latest deploy failed because low-memory mode lacked separate DB; previous live deployment remains. No paid API, no new BIFOR weights, no persistence requirement. Graphify source 6a1f9de verified generated/docs only; consulted frontend-backend-api and transaction-safety, actual main/adoption routes/seed/low-memory runtime, UI, tests and workflows. Token/time unavailable. Await exact seed and CI before release.

### PR #26 — source-only seed materialized and operational audit repair
- Seed preparation workflow 47541182502/job 145739580596 SUCCESS, verified CC BY source-only SQLite from run 47532224685; 80 source labels, 240 source images, no vectors; tracked 2695168 bytes, SHA256 bb1165f73668f90178de19b28a4fb3f8341c694c71f59c1cb95586f22c0bf4e6, binary blob d198747f3f286db934b3a8c286000d942336a803, source commit 1b858542. New PR #26 on same branch. First document audit failed due outdated active PR 24; update active PR to 26 and explicit care/deployment source coverage; retain unchanged operational/strict review gates. Add ordinary browser intake proof and live-mode health marker, read-only live provider smoke (uses existing demo auth or owner-supplied secret, no secret prints). No BIFOR model downloaded or stored for source seed preparation. Model-only XGBoost academic/noncommercial demo owner scope; no real clinical claim. Deployment path /tmp/adoption-only-demo-80.sqlite3, opt-in ADOPTION_ONLY_MODE=1 and SHELTER_BIFOR_ENABLED=0, explicit existing acknowledgment. No persistent storage or paid upgrade. New exact head CI required.
