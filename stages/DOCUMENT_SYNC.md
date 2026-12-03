# Document synchronization and lifecycle — initial implementation

Current development state: [CHECKPOINT](../CHECKPOINT.md). This file is the operational contract, not a claim of completed acceptance.

- Machine-readable scope and authority map: [DOCUMENT_SYNC.json](DOCUMENT_SYNC.json). Existing source code, schemas and frozen protocols remain authoritative. Graphify remains the existing source navigation and fingerprint service; do not introduce a parallel graph.
- Run from repository root: `python scripts/document_sync.py --base HEAD~1 --output document-registry.json --check`. For a PR, use its actual base SHA. Use `--index <fresh-index-directory>` to additionally verify Graphify content and graph hash. The CI artifact is derived, not a checked-in duplicate.
- Registry records tracked paths and Git blob identifiers, managed document/source relationships, test leads, independent generation/protection properties and exact duplicate candidates. UNKNOWN is not unused. STALE means source changed or a prior receipt no longer matches. Initial UNKNOWN is an explicit migration backlog, not an assertion of correctness. No automatic deletion.
- Review process: read the impacted source and relevant Graphify topic/module; correct affected text or explicitly explain why it remains valid. Add an entry to DOCUMENT_REVIEWS.json keyed by group id with source_fingerprint and document_blob from the audit plus a nonempty reason describing the actual content verification. A matching receipt is an attestation, not independent proof. Never refresh a receipt solely to pass CI. A changed critical group without a matching receipt fails the check. Existing UNKNOWN groups need review before final acceptance.
- The bootstrap source is fixed to the previously verified N-E04 SHA; do not move it to hide stale information. Generated index files are managed solely by the existing safe Graphify publisher. Historical records and frozen data are not cleanup candidates. Inspect migration, dynamic imports, workflows and deployment before proposing deletion.
- Initial limitations: declared group dependencies, explicit relative Markdown links, exact Markdown duplicates, explicitly registered Python symbol/line checks and bounded Graphify module lead propagation are implemented; general function/line/API validation, full impact coverage, general live external status validation, semantic duplicate review, incremental generation of additional docs and paired workload evaluation remain pending. The gate is a PR check; repository branch rules must separately require it. No paid API. Do not claim a complete lifecycle system.

## Graph-aware incremental impact

The PR audit uses the existing committed Graphify index. If it is fresh it verifies the graph hash; if the source changed, `--allow-prior-index` validates the old snapshot against its own source SHA and labels the result `prior_graph_only`. This is not freshness acceptance. The existing Graphify build/publish workflow independently rebuilds and verifies the new source. Before final research acceptance run the strict audit with a freshly built index and without `--allow-prior-index`. Ordinary releases remain subject to the source-bound consistency audit and the independent fresh Graphify build. Only changed source module pages plus at most two levels and 60 nodes are read; static edges are possible impacts, never proof of actual behavior or absence of dependencies. Review missing module pages, truncation and unmapped sources. Explicitly registered Python AST definitions and optional line anchors are checked against the committed code; dynamic symbols and assembled API routes still need actual verification.

## Active state and final gate

CHECKPOINT.md top block is the sole current branch/PR/phase state; text after the first separator is historical. CI compares active branch and PR against the event, and rejects N3/NF starting before N2 verification. TEST_EVIDENCE.md is append-only relative to the fixed bootstrap snapshot; protected changes are reported, never silently certified. Draft PR audit permits bootstrap UNKNOWN groups and verified prior Graphify snapshots for development. By default a non-draft PR runs the strict `--final` research gate: fresh Graphify, no unreviewed managed documents, unresolved changed-source/graph-impact coverage or protected change backlog. A failed gate must not be bypassed or reported as passed. The owner-authorized operational-only release scope below is separate from formal research acceptance; scope coverage and receipts still need completion. The existing Graphify publisher commits only generated index files when the indexed source is still current, and its commit message does not request skip CI. A pure generated-file or receipt-only push may match path-ignore filters; PR jobs and the branch publication job are separate. Verify actual checks and the exact generated tip, and explicitly dispatch the existing Graphify workflow on the improvement branch when its push trigger did not run. Never confuse a prior CI SHA with the new source. Branch-protection enforcement is not verified by this implementation.

## Reviewed exceptions and generated report

DOCUMENT_REVIEWS.json has five review sections: `documents` (per-group source_fingerprint, document_blob and reason), `coverage` (exact coverage_fingerprint and reason after checking all reported indirect/unmapped leads and dynamic dependencies), `protected` (per-path old_blob, new_blob and reason, never a bypass for frozen or append-only evidence), and `lifecycle` (per-path current blob, reviewed state REDUNDANT/DEPRECATED/ARCHIVED, reason and optional existing replacement), and `deletions` (per-path old_blob and reason for an authorized non-generated deletion, with an existing replacement when applicable). Protected files cannot be classified for cleanup by this receipt. No automatic deletion. Audit does not create receipts. A changed fingerprint invalidates the corresponding review. The --summary option generates a deterministic concise Markdown impact report from the same registry; no manually duplicated report. Registered literal route declarations are checked by AST (not a substitute for runtime OpenAPI, router prefixes or HTTP tests).

## Subsequent implementation: runtime contract and protected history

A pending document receipt explicitly sets `status: pending` and binds the source fingerprint and document blob. It permits draft development only; the document remains STALE and `--final` rejects it. Only an actual reviewed receipt marks CURRENT. The registry reports the exact hashes and changed sources. Frozen file checks compare both bootstrap and PR base; append-only evidence is checked across first-parent changes since the fixed bootstrap as well as the PR base. Non-generated deletions require an explicit old_blob/reason review in `deletions`; protected and immutable checks remain independent. No cleanup was authorized by this increment. The existing Graphify build reuses its fresh index for a diagnostic strict audit and publishes the report without rebuilding the graph. `tests/generate_runtime_contract.py` uses the isolated HTTP test fixture and actual `app.openapi()` plus runtime `FUNCTIONS`/Pydantic schemas; it checks registered required fields and model allowlist and generates a deterministic runtime contract artifact. Registered routes are only a subset, not proof of full API, role, or business coverage. The new `sync` group covers the lifecycle tool itself. Full content reviews, workload comparison and design consistency still require completion.

- 2026-11-29 user-authorized early N3 development is a narrowly recorded exception to development ordering, not acceptance. `--final` still rejects unverified N2 or N3; NF cannot start with unverified N2.

N3 source mapping includes navigation, design and animal pages; historical N2 visual replay uses its fixed source. N3 has separate current-source paired capture; pending reviews remain pending.

N3-03 adds chat, form, camera and evaluation authorities and automated axe diagnostics to N3 mapping. Pending source receipts are not semantic certification.

N3 paired scripted interaction-cost test now belongs to N3 source mapping; no claim of real user evaluation.

N3 evidence now includes 320px supplemental reflow, login and a dedicated disposable caregiver task fixture. Actual results, not the planned number, control acceptance.

N3 workflow now installs the declared backend requirements rather than a partial list to exercise the real evaluation page. Model and business logic unchanged.


Deployment Gate documentation is managed in the authority map with scripts/deployment_gate.py, tests/test_deployment_gate.py, both Vercel config files and deployment-gate.yml. Pure documentation, generated Graphify and registry changes do not trigger Vercel; existing document reviews and strict gate remain unchanged. See [DEPLOYMENT_GATE.md](DEPLOYMENT_GATE.md).

## V9 authority coverage supplement

The care guide also depends on the concrete weekly schedule, report journal, recovery services and regression fixtures. Research documentation depends on scenario execution, benchmark and comparison contracts. The updated authority map binds pending reviews to exact source fingerprints; pending is not reviewed and cannot satisfy strict final acceptance. PR #7 active checkpoint is updated without claiming N2/N3 verified.


## Amendment scope extension

Map amendment backend, bounded chat, UI/photo and new acceptance contract to managed groups; add separate amendment review group and seven live OpenAPI route checks. Freeze the new operational contract separately from prior v2. Source-bound pending receipts represent scoped review only; strict independent final review remains required.


## Versioned evaluation separation candidate (2026-11-30)

Source ab8693cef48b492d3d1f446c048e56dae83bda18: current operational contract is independently required at 100% and all safety assertions in offline and mock modes. The legacy v2 workflow/paired metrics and isolated evaluation test are replayed unchanged against fixed V9 source 684580d508b27da8efc5408d7f6baf86d24116e3, rather than expecting retired withdrawal behavior on the new service. Historic failures on the new source remain evidence. AI evaluation page executes the current isolated operational 189 cases, labels its policy and source digests, and uses a new cache key; semantic metrics remain explicitly scoped to the 149 annotated unchanged cases. No thresholds, original corpus, Vercel settings or real Gemini modified. New CI evidence pending; no release approval.


## Owner-authorized operational release scope (2026-11-30)

The owner requested the current PR #11 be released to main after resolving CI, then the actual Vercel production outcome be checked. For this PR only, the `production-release` maintainer label and exact PR-bound authorization in the active CHECKPOINT are both required. The normal document audit, lifecycle contract tests, reproducibility, source-bound pending receipts, immutable/append-only protection, references and deletion checks remain mandatory. The independent Graphify workflow must build and verify the exact source and perform its normal fresh document audit. All existing operational, browser, responsive, research regression and frontend-build workflows must complete successfully before merge; no test threshold or frozen dataset changes. Other non-draft PRs retain the strict research gate by default. The unchanged `--final` criteria can also be executed independently through `document-consistency.yml` with `research_final=true` and optional `research_base` (fresh graph rebuilt in the job); a failed final gate still fails that run. Production release is not N2/N3/NF verification: pending receipts, Graphify impact review, manual/device/assistive-technology and independent evaluation remain open. The Vercel read-only build gate is not a deployment receipt; verify the exact main SHA's provider status after merge.

## PR #12 source coverage (2026-12-01)

Expanded the authority map to include report-note normalization, care dialogue, consistency diagnostic/test, personal/manager calendar, amendment cards and notification center, and added notification read/list runtime contract paths. Existing strict final acceptance, protected evidence and frozen corpus rules remain unchanged. Pending source-bound receipts do not approve this candidate.

## PR #12 rule-derived guide and remaining operational acceptance (2026-12-01)

The four care graphs are generated from backend RULES/GROUPS/next_task, with explicit annual vaccine, sterilization provenance and readmission edges; task color authority is shared with the schedule. A read-only authenticated guide route exposes public workflow and role/confirmation metadata from the registry. Chat suggestions and common prompt examples only populate the composer; explicit send and existing server confirmation remain required. Injury observations support scoped explicit pronoun references and additional injury vocabulary; candidate task selection is limited to today's owned legal tasks. Affected-assignment notifications reuse the existing outbox and shared query in the bell; no new write authority or offline push. Added HTTP rule graph, 24h/30m boundary, rejection and browser prompt-fill regression tests. Exact-head CI pending. No real production SQLite access, paid model invocation, independent manual acceptance or deployment.

## PR #12 exact-head verification and consistency diagnostics

Graphify still builds and audits on CI; the publisher now keeps an intact committed index when the indexed source fingerprint is unchanged. The generated-only commit message no longer requests skip CI. A separate non-source verification manifest can trigger all existing PR workflows on the final tree without a bot-generated moving HEAD. No acceptance criteria are relaxed. Added publication guard regression on evidence-only commit, corrupted graph and modified source. Read-only diagnostic --include-evidence now compares live and cached findings, emits limited source records without notes/photos, and fingerprints the evidence. It never repairs production or makes medical conclusions. Resource pool counts follow the same search and skill predicates as the list; daily totals derive from backend capacity/availability and assigned tasks. Latest source CI pending.


## PR #12 owner-authorized operational release (2026-12-01)

The owner explicitly requested `程式外觀問題解決了就可以了，上傳main`. Extend the existing PR-bound operational release path only to PR #12 with the exact dated active-checkpoint marker and production-release label. All ordinary CI, fresh graph build, source-bound consistency checks, immutable tests and operational acceptance remain required; the strict research --final command and criteria are unchanged for research and all other PRs. Prior exact head 2ed10b74950faf2e78d4d787dc40d402580f404f passed 12/12 workflows and responsive 98 captures, zero overflow, small targets, axe violations and page errors. Research, actual production consistency finding and independent manual accessibility review remain open; no claim of N2/N3 VERIFIED.

## Governance increment — retired model page (PR #13)

The removed `frontend/src/pages/EvaluationPage.tsx` is no longer a current N3 source authority: the legacy URL is defined in `frontend/src/App.tsx`, redirects to current AI evaluation, and is verified by `tests/capture_n3_ux.py`. Its prior implementation is retained in Git history; deletion review binds the PR-base blob and identifies the replacement route. Protected training files, models, frozen data and evidence remain untouched. Candidate review receipts remain pending; this is not final acceptance.

## Governance — legacy documents and dependency cleanup

Historical README and research/test-result snapshots retain original bodies, receive a prominent historical scope notice and exact-blob ARCHIVED lifecycle review; current README links to authority sources. Do not interpret historical model/reset/withdrawal commands as current operational procedures. Legacy adapters and compatibility CLI remain archived/deprecated rather than deleted. Dependency cleanup uses existing lock graph reachability and mandatory npm lock-only reconciliation/clean install in existing CI, not dependency version upgrades. The document authority map and independent strict gate are unchanged.

The current dependency-aware source map explicitly includes `frontend/package-lock.json`, `backend/requirements.txt` and the cold-start/retired-route regression, so future dependency changes invalidate the appropriate semantic or care review. The 32-case static retrieval benchmark belongs to the existing retrieval group. No final gate or protected-history rule changes.


## 2026-12-01 — PR #14 retired-asset removal

Owner explicitly authorized removing only verified retired-exclusive model/training assets from the current tree. The earlier archival-only decision is superseded for these assets: models/* and stage2_training/* protection is removed, with file-specific deletion receipts and pinned historical replay. Other protected/immutable patterns and strict final gate remain unchanged. Remaining archival/compatibility candidates are not implicitly authorized as safe to delete without dependency evidence. See RETIRED_MODEL_HISTORY.md. Independent review pending.


## 2026-12-01 — PR #14 production release scope

User explicitly requested PR #14 operational merge after fixing errors (2026-12-01 10:10 Asia/Taipei). The existing production-release mechanism adds only PR #14's exact authorization marker; strict research-final criteria, all ordinary operational CI and protected-history checks remain intact. This authorization is scoped to PR #14, not future releases.


## 2026-12-03 — PR #16 continuation

Bind semantic group to actual chat_telemetry and chat_page_context authorities; register additive manager preview/read API contracts. Draft scoped receipts remain pending and do not establish formal independent review. Exact source/document hashes must reflect the new tree. Historical frozen corpora and full release gates unchanged.


## 2026-12-03 — PR #16 natural-language schedule and shelter knowledge

Map the new runtime extension module backend/chat_extensions.py to existing impacted source groups; no new document exception or acceptance rule. Actual review receipts still bind exact source fingerprints and document blobs. Do not refresh merely to obtain a green gate. See source/evidence and matrix for incomplete acceptance.


## 2026-12-03 — PR #16 T01 scoped source review follow-up

Reviewed `scripts/document_sync.py` evaluate/final_errors and the current Graphify workflow, including its audit dependency and branch-only publisher. A matching pending receipt permits development but remains STALE; final acceptance still rejects every pending managed group. The pull_request Graphify job does not publish to the improvement branch; the push or workflow_dispatch job on that branch may publish only after the existing fresh audit succeeds. Receipt-only changes are excluded by the Graphify push path filter, so after a legitimate maintenance review use `gh workflow run graphify-index.yml --ref improve/core-architecture-20261203` if no branch run was triggered. No change to code, hashes, status, protection, or acceptance criteria. Actual maintenance receipt review is still outstanding; the present scoped content corrections are not independent certification.


## 2026-12-03 — complete diagnostics on failed ordinary audit

The fresh Graphify job collects ordinary `--check` and strict `--final` registry/summary results even when `--check` returns nonzero; the ordinary failure still fails the job. The strict diagnostic retains its existing exit policy (exit 1 is a diagnostic, other nonzero exit fails). PR comparison of the same 32 fixed locator cases runs only after fresh graph validation succeeds, independently of the ordinary audit outcome. The PR base comes from the PR event, not a moving branch tip. Publisher requirements, document receipt requirements, final research acceptance and protected evidence are unchanged. A failed review still blocks publication and acceptance.

The freshly validated isolated graph is also retained as an artifact on later audit/benchmark failure; the build remains failed and the publisher is skipped. No artifact is treated as a review or branch publication.


## 2026-12-03 — Actual review findings at 59c82f3

[Ordinary audit](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47088446414/job/144190691704) and [fresh Graphify audit](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47088446451/job/144190692706) report six unacknowledged STALE groups (semantic, care, retrieval, sync, n3, amendment). All 10 other workflows succeeded. The fresh audit has no invalid references or unreviewed deletions, but lists two unmapped changed sources: backend/care_photos.py and backend/tools/inspect_duration_evidence.py. Actual code/callers verify they are care dependencies; photo writer is also used by amendment submission. Extend the existing source/authority map narrowly to those paths and the existing weekly regression test, so future changes invalidate the relevant reviews. Do not remove any original scope or change the gate. The prior audit's protected review backlog includes backend/weekly_schema.py and stages/07_EXPERIMENT.md; coverage_reviewed is false, N2 and N3 remain IN_PROGRESS and NF NOT_STARTED. After these content/map corrections the earlier source/document fingerprints are not a valid receipt for the new tree. Re-run the existing audit and obtain current fingerprints. [evaluate/final_errors](https://github.com/Yeargao/shelter_complete_ready/blob/59c82f3f9d9f05f47f21f2c746968fe89cdff73d/scripts/document_sync.py#L114) verifies matching hashes/reason/status, not semantic correctness; pending is not CURRENT. The workflow release-scope cases only name PR 11, 12 and 14; no PR16 exception or label change. No review receipt, approval, release waiver, workflow, bootstrap, protected-data or frozen-corpus modification is made. These are actual scoped source/content findings, not a claim of independent exhaustive review.

### N2 diagnostic dependency scope (2026-12-03)

The semantic and research groups explicitly include tests/nl_development_metrics.py and tests/run_natural_language_candidate.py. The development diagnostic runner is a dependency of both semantic interpretation and research evidence; missing telemetry is not accepted as formal correctness. Review receipts remain pending, with exact source/document fingerprints. No final gate, immutable source rule, or independent-review requirement changed.

## N3 nested modal isolation dependency

Map the shared modal isolation hook to N3 and the amendment UI, and CameraCapture to amendment; the report form already uses that camera component and the hook changes its background accessibility. Existing audit, strict acceptance and source fingerprint rules unchanged. Pending review evidence is not a reviewed receipt.

## 2026-12-03 — PR #16 operational release authorization

Owner expressly directs “不用實機驗收了 直接推上main” at 22:16 Asia/Taipei. Add only PR #16 to the existing production-release marker allowlist; the exact active CHECKPOINT marker and production-release label remain required. Ordinary document/Graphify audit and all operational CI remain mandatory. The research --final command, thresholds, independent review requirements and protected evidence remain unchanged. Physical-device and screen-reader speech acceptance are not prerequisites for this operational release but remain unverified for research; N2/N3/NF are not certified. The 6089904 candidate completed 12/12 PR workflows and published Graphify; regenerate the index and verify the new exact-head CI because the authorization workflow source changed.
