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

## P17-DG 候選治理規格（shadow，待獨立核可）

本節對應 P17 文件治理補充規格 v1.0，來源 SHA-256 為 `79ecf458c66821f30f8a53140e262dd2c8990d6c56bbdcda3ab1ab9d5ecedbe1`。A–D 與 GUI-01–15 的權威驗收索引仍在 [需求矩陣](REQUIREMENTS_MATRIX.md)。DG-01 的比較基線是 main `ec7dfe5154e844772f82be68978fc4851645ad58` 與 PR #17 `ca3193e9e6b927864c02118d4fc03b50986dd7d3`。普通文件 gate 報 semantic、care、n3、amendment 四組需要審查。舊憑證綁定整組匹配檔案的 Git blob 以及文件 blob；任何匹配檔案的內容變更都會改變結果。這四組的實際變更包含業務功能，不能據此宣稱四次誤報。已提交索引記錄 bb45bd1。既有 CI 同時在新建的索引上執行文件驗收，因此同一憑證失效可以令兩條 workflow 變紅。Graphify 產物及審查核可是兩種不同證據。

**DG-02 與 DG-03**　沿用 [registry](DOCUMENT_SYNC.json) 的 groups、authorities、references、sources 和 tests。governance_shadow.contracts 為 P17 A–D 提供固定 ID、唯一 authority_group、程式定位及 requires 邊。安全及 RBAC 連結 care、amendment，介面連結 n3，語意契約連結 semantic；研究、治理、上線及索引各自保留原有 authority。檔案分類和收錄範圍在報告的 file_classes、files 及 groups。交付進度必須對應實際版本；混有現行條款的需求矩陣維持作用；既有歷史、不可改與 append-only 規則繼續執行。變更分類或替代來源需獨立核可。未登記的規則保守使用現有檔案級契約或 UNKNOWN。

Git tree 差異同時保留刪除及新增路徑。Python AST 用於找出有實證的符號變更，requires 的反向遍歷列出可重現的傳遞路徑。每組提供來源、靜態圖線索、scope_digest、舊狀態及 required_actions。可證明是現有裝飾性品牌圖示的單一圓角變更時，shadow 可維持無關群組的範圍指紋；此證明綁定前端樹、整份樣式及唯一宣告，適用半徑 0–20px。仍檢查 UI。新增消費者、改變警告可視性、改名、不明動態來源及過期索引均無法使用此證明。它是待獨立審查的窄範圍提案。

**DG-04 遷移與回復**　預設使用舊 gate；shadow 與其使用相同的 base/head，讀取歷史憑證，比較舊結果與新範圍，不寫回。scope_digest 涵蓋版本、治理程式與規則、文件、直接及傳遞來源。ILLEGAL 或 UNKNOWN 證據不得放行。正式切換由既有授權者在受保護環境核可，先保存舊政策、已核可的範圍與驗證器版本。讀取 GitHub 審查時逐項核對使用者、現行權限、最後決議、提交、時間和整個範圍標記。缺少受保護授權來源時回報 REVIEW_UNTRUSTED。重算或撤回舊版本時使用版本控制恢復經批准的設定，繼續執行舊 gate，保留每筆歷史。禁止以更新 receipt hash、pending 或 shadow 結果替代核可。

**DG-05 至 DG-07 操作**　下列命令自專案根目錄執行。Graphify 需要 workflow 鎖定的版本及尚不存在的輸出目錄。GitHub Actions 使用該次 PR 事件 base 與 checkout 的 head；本機需傳入同一對 SHA。提議但尚未提交的變更可以用 `--impact-only --proposed-path PATH` 做預檢，回傳 UNKNOWN。完整報告包含 legacy gate 與 shadow 的結果。各命令保留個別 exit code。

```bash
base=$(git rev-parse origin/main)
python -m unittest discover -s tests -p 'test_document_*.py' -v
python scripts/build_graphify_index.py --output /tmp/p17-fresh-graph
python scripts/graphify_retrieval.py --index /tmp/p17-fresh-graph verify
python scripts/document_sync.py --base "$base" --index /tmp/p17-fresh-graph --impact-only --output /tmp/p17-impact.json
python scripts/document_sync.py --base "$base" --index /tmp/p17-fresh-graph --expected-branch p17/gui-local-rescheduling --expected-pr 17 --output /tmp/p17-registry.json --check
python scripts/document_sync.py --base "$base" --index /tmp/p17-fresh-graph --expected-branch p17/gui-local-rescheduling --expected-pr 17 --output /tmp/p17-final.json --final
python scripts/document_review.py --registry /tmp/p17-final.json --output /tmp/p17-review.json
```

生成來源包括現有 runtime OpenAPI／Pydantic、靜態 Graphify 及 CI 報告。索引須核對來源 manifest、固定 extractor、graph checksum、模組與主題完整清單及頁面雜湊。由獨立 runner 建立並保存候選 SHA 的 artifact；分支可自行修改的 metadata 不能證明來源可信。生成失敗、工具執行錯誤及版本不一致應分別保留 log 及退出碼。CLI 的 impact-only 回傳 1 表示還需處理，2 表示無法完成分析。舊 `--check`、`--final` 照常執行。CHECK_EXECUTION_ERROR 需先修復工具；REVIEW_STALE 要送審文件與列出的依賴；GRAPH_INDEX_STALE 要重建核對；POLICY_MIGRATION_REQUIRED 要交由受保護的政策維護者。

PR 檢查涵蓋純文件／純證據提交，各工作流程繼續使用原檢查名稱。release 預檢核對 12 個 PR workflow、精確 base/head、GitHub reviews 及舊 strict gate。真實執行的獨立治理 gate、可信 source 與授權名單必須由維護者依現行制度提供。若使用本候選介面，授權資料從 base 的 registry 取得，欄位 governance_review_authority 為 login 對群組 ID 的映射，治理變更另需要 governance 範圍；審查者只在核對全部個別範圍後才在 GitHub 決議中引用計算出的完整 P17-DG 標記。僅在候選分支新增此欄位不生效。預檢工具不具發布或簽核權。N2/N3 狀態、保護規則、PR、部署服務與正式 smoke 需另以受信證據核對。


### P17-DG browser CI source mapping

The exact `.github/workflows/chatbot-isolated-browser.yml` is an evidence dependency of semantic and N3 because it executes the shared browser acceptance suite and frontend build/unit checks against an isolated synthetic database with model access disabled. Both groups already include the browser test source. Map the workflow additively; the prior source audit identified it as unmapped after PR trigger changes. Keep legacy and shadow checks, source-bound receipt invalidation, and independent protected-policy review unchanged. No review approval is implied.


## P17-DG solo Owner authorization — shadow increment (2026-12-04 Asia/Taipei)

The Owner explicitly authorizes development and testing of a separate operational governance migration, conditional on all P17 and DG acceptance. This is not a signed receipt or permission to release an unaccepted candidate. Independent research review and strict --final remain unchanged. The new detached-signature primitive uses OpenSSH Ed25519-compatible signatures with fixed principal `owner` and domain `p17-governance-bootstrap-v1`; it binds repository, PR, exact base/head, policy version and digest, scope/evidence digests, nonce and expiry. The trusted runner must supply an independently enrolled signer file and independently pinned SHA-256, independently computed expected payload, trusted clock and replay ledger snapshot. Candidate files, GitHub login, labels and AI-writable settings are not trust anchors. The proposed maximum lifetime is 24 hours; this is a candidate design choice, not a live policy. A successful primitive result is NOT a consumed receipt or authorization; atomic replay prevention, protected enrollment and execution, revocation, signed migration/rollback, per-scope operational evidence, comparison, exact-branch Graphify publishing and integration are still pending. Do not use this helper to bypass the current gate. Fixture keys are disposable and never real Owner keys.


## P17-DG shadow transactional authorization ledger (2026-12-04 Asia/Taipei)

The existing signature verifier now permits a separately signed rollback kind in the same domain; the kind is signed and must match trusted expected payload. The new isolated SQLite shadow ledger requires explicit initialization on an empty database with an independently pinned signer and baseline policy. It stores exact challenges, nonce state, policy epoch, prior digest and append-only event records. BEGIN IMMEDIATE serializes verification and consumption; a failed signature, stale epoch, revoked challenge, unknown nonce, failed transaction or expired payload cannot mutate the shadow policy. Rollback requires a new signed challenge targeting only the immediately previous digest. The ledger is not the production database; no real policy file, receipt, release check or GitHub setting is changed. Its path, permissions, enrollment, trusted clock and expected report must be controlled externally; a candidate-created or AI-writable DB is not an authority. A copied/reverted ledger would defeat replay protection, so external storage anti-rollback, key revocation/rotation and independent execution remain prerequisites. Four new real-signature tests cover concurrent consumption, stale/revoked/expired challenges, signed rollback and injected SQL failure. The strict independent research gate stays unchanged. Candidate test status pending.


## P17 exact workflow/job evidence (2026-12-04 Asia/Taipei)

The read-only preflight adds a candidate manifest of 12 workflow paths and 37 expected jobs. Require 34 successful jobs and the three specifically skipped PR jobs (real-gemini, graph publication, deployment provider evidence); no paid model or production deployment job is run merely to satisfy a PR check. Bind each job to the exact workflow run ID, head SHA and run attempt, reject duplicate/missing/unexpected jobs, incomplete inventory and other skips. Re-read the latest inventory before returning to detect new runs/attempts. Partial reruns without complete same-attempt evidence fail closed. Existing review, legacy and strict research gates remain mandatory. Pin the manifest and verifier outside the candidate checkout for future operational use. No check is posted. The proposed required aggregate check must be bound to a separately controlled GitHub App identity, not simply a name. No app or production check is enrolled in this candidate.


## P17-DG scoped Owner content review shadow ledger (2026-12-04 Asia/Taipei)

The candidate now supports a separate owner-document-review purpose and signature namespace. A trusted runner issues a challenge bound to exact reviewed base/head (historical provenance), policy version/digest, group, scope digest, evidence digest and nonce. The 24-hour window is for signature ingestion only. Atomic consumption records a historical scoped content review, not release permission or independent research approval. A later unrelated head does not invalidate the recorded review if group, policy version/digest, evidence, scope and policy epoch all match. A changed scope/evidence, revoked latest review, changed policy epoch or absent ledger requires a new review; rollback cannot resurrect previous epoch receipts. Revocation preserves history; a later stale/revoked review must never fall back to a superseded one. The trusted caller must independently derive all expected inputs and protect ledger storage, clock, key and revocation capability; these helpers do not activate CI or post checks. No genuine Owner review was recorded. Strict research and existing ordinary gate remain unchanged. New fixtures use disposable keys and databases.


## P17-DG integrated operational shadow plan (2026-12-04 Asia/Taipei)

The existing document governance report now includes an operational_shadow plan and policy digest. It lists per-group scope/source/document bindings, required tests, and proposed reuse, bounded decorative auto-validation, Owner review, migration or blocking routes. A stale or unknown graph, unresolved impact, non-review errors, coverage/protected review gaps remain blocking; narrow decorative validation requires a registered test and cannot apply to safety/governance. Every route is a proposal, evidence_digest is null until actually reviewed, and authorization is always false. The legacy check and strict research gate are unchanged. Scope challenges now snapshot the latest same-group review state when issued; a later accepted or revoked scope makes older pending authorizations stale. Scope status reads policy and receipt in a single SQLite snapshot. No real owner enrollment or receipts; the shadow schema is not a migration of any production database. New tests cover route boundaries and stale pending signatures.


## P17-DG unsigned Owner review packet (2026-12-04 Asia/Taipei)

The existing PR17 Graphify build now exports owner-review-packet.json in its document-fresh artifact, even when the ordinary gate fails, after the graph has been verified. It binds explicit event base/head, P17 checkpoint, fresh graph fingerprint, policy and scope digests, original document blobs/source fingerprints, direct PR and historical baseline changes, contract/graph leads, test references, ordinary and strict errors, coverage and protected review backlog. It checks the legacy/shadow group bindings and refuses mismatched or stale input. CLI: `python scripts/document_review.py --prepare-owner-packet --registry <fresh-registry> --expected-base <actual-base> --expected-head <actual-head> --output <new-file>`. Exit zero means export only. No existing file overwritten, no receipts or signatures created, no new workflow, no change to either gate. Candidate-generated data is explicitly untrusted; the Owner must review actual contents, independently recompute the audit using a protected verifier, and control signer and ledger outside the AI-writable repository. The packet digest is not a signature or a ready-to-sign migration challenge. A genuine signed approval and operational cutover are still absent. Do not sign opaque digests without reviewing the corresponding content. No independent research acceptance is implied.


## P17-DG independent rollback anchor candidate (2026-12-04 Asia/Taipei)

Guarded shadow operations accept a separate SQLite anchor connection controlled by the independent verifier. Explicit one-time enrollment is allowed only for an empty anchor and a genesis ledger; existing ledgers are not silently re-anchored. The checkpoint commits a digest of all four ledger tables and SQLite schema, preserving an append-only sequence in the anchor. The independent anchor is locked first, then the ledger; compare prior digest, perform existing signed/CAS operation, append checkpoint, and commit. A restored ledger, modified rows/schema, missing or wrong anchor, or independently revoked signer is blocked. Guarded scope status validates anchor and scope inside the same lock/snapshot. Failed operations do not advance the anchor. If the ledger commit succeeds but the anchor commit fails, no success is returned and subsequent guarded operations fail closed on divergence; no automatic reseeding or replay. Owner-controlled signer revocation in the independent store permanently stops guarded operations; no automatic key rotation/re-enrollment. Legacy unanchored functions remain shadow fixtures, never release authority. A separate SQLite file is NOT sufficient against an attacker who controls or can restore both stores, and SQLite does not supply a hardware monotonic counter or off-host durable trust by itself. For real use the Owner must provide independently controlled rollback-resistant anchor persistence, storage ACLs, trusted verifier code and clock, and explicit recovery/rotation authorization. This candidate is not a live enrollment, signed policy migration, or release authorization. Five new tests use disposable keys and temporary databases, including actual restored backup, distinct paths, revocation, injected second-commit outage and concurrent consumers. No production database or gate changes.


## P17-DG paired workload and independent packet recomputation candidate (2026-12-04 Asia/Taipei)

DG-T20: existing document_review CLI adds `--recompute-owner-packet --expected-base BASE --expected-head HEAD --index INDEPENDENT_INDEX --compare-owner-packet CANDIDATE_PACKET --output NEW_PACKET`. It reruns the same document_sync.audit over exact Git objects and the supplied fresh exact-source index, verifies the same scope and compares the entire recomputed packet, not merely a digest supplied by candidate. A mismatch or stale source refuses export. Existing Graphify PR step exercises the same command with its own fresh graph for real integration; this checks consistency, not independent provenance. For real Owner use, inspect and pin the verifier and its imports separately, use an isolated Git object store and independently built pinned offline Graphify index, and compare to the candidate packet. Never execute unreviewed candidate scripts with Owner credentials. Equality is not authority or approval; independent identity/storage and policy migration remain prerequisites.

DG-T25: add nine fixed source-informed paired scenarios including single decorative radius, progress-only, business rule, warning hidden, unknown dynamic source, protected history, governance changes and a 256-contract cycle with 128 changed files. Compare legacy evaluator versus legacy+shadow on identical inputs; one warm-up, three measured repeats, independent Python allocation peak sample, deterministic result checks, literal expected non-reuse sets, unknown/extra/missing counts, zero model/GPU calls. These are development fixtures (not an independently labeled or real historical case set). The existing four P17 historical review failures involved actual business changes; no actual unrelated historical false-positive incident has been established, so the original target is corrected to conservative scope discrimination and demonstrable fixture behavior, not a fabricated historical incident. No invented performance threshold or claim of speedup; independent larger workload, true CI cost history and real approved scope acceptance remain unverified.


## P17-DG guarded SQLite namespace hardening candidate

Guarded ledger and anchor connections must be persistent, dedicated, distinct stores without attached databases or TEMP schema objects. SQLite unqualified lookup prioritizes TEMP over main; an earlier TEMP checkpoint can otherwise obscure durable signer revocation or redirect writes. Enrollment, guarded reads/writes and standalone signer revocation reject such connections before operating. This is connection-level defense in depth, not an independent trust boundary or a defense against an actor controlling trusted verifier code or both stores. Existing signed operations and fail-closed divergent-store behavior remain unchanged. Two regression fixtures pending exact CI; no real enrollment or authorization.


## P17-DG planned signer rotation candidate

Planned rotation requires the independent verifier's exact expected payload, pinned single canonical Ed25519 old/new signer files and two valid signatures in the dedicated p17-owner-key-rotation-v1 namespace. Bind current policy digest, epoch, anchor sequence and ledger digest plus unique nonce, repo/PR and at most 24-hour ingestion window. Under existing anchor-before-ledger locks, check current state, reject retired signer pins and reused nonces, advance signer pin and epoch by CAS, retain signed history and append an anchor checkpoint with the new pin. All old-epoch pending challenges and scoped reviews are stale; new reviews must use the new signer. Rotation history includes public verification material and signatures only. The existing guarded two-commit failure model remains fail-closed. This path cannot recover lost/compromised keys, revoked trust, rollback or damaged storage. Do not reseed either store or automatically re-enable a signer. Independent recovery authorization/storage and actual external verifier remain required. No release permission, receipt, gate activation or real key enrollment. Three development fixtures pending CI.


## P17-DG read-only recovery inspection candidate

When the guarded operation fails or key is lost/compromised, stop writes and preserve the ledger, anchor, backups and logs independently. Do not automatically reset the anchor from the ledger, restore an old ledger, re-enable a disabled key, or reuse an unconsumed challenge. The independent verifier must obtain the latest authoritative monotonic checkpoint externally, with exact JSON fields seq (positive integer), ledger_digest and signer_pin (64 lowercase hex), disabled (integer 0 or 1). The candidate CLI inspects consistent, quiesced copies (use proper SQLite backup tooling outside this command, not a raw copy of a live WAL database): `python scripts/document_review.py --inspect-owner-recovery --ledger-snapshot LEDGER --anchor-snapshot ANCHOR --trusted-checkpoint CHECKPOINT --backup-snapshot OPTIONAL_BACKUP --output NEW_REPORT`. Omit optional backup argument if absent. It opens files mode=ro/query_only, checks integrity, exact anchor binding, current signer and logical ledger digest; a matching backup is evidence for independent review only. A revoked signer or stale anchor stops inspection before any candidate can be treated as matching. Existing files are never overwritten, no actual recovery is performed. Exit zero means consistent snapshot only, not a release or recovery approval; divergence returns nonzero even when backup matches. This is not live atomic observation and cannot establish trust if the supplied checkpoint is candidate-controlled or stale. Actual recovery still requires independently authorized forward-only recovery, preservation of divergent evidence, revocation of previous authorization epochs/nonces, verified new trust root and external monotonic persistence; no automatic or agent-only recovery permitted. Three development fixtures pending exact CI.


## P17-DG classic branch protection identity diagnostic candidate

An independently controlled verifier may run `python scripts/document_review.py --inspect-owner-branch-protection --required-check-context <PINNED_CONTEXT> --required-check-app-id <PINNED_POSITIVE_APP_ID> --output <NEW_REPORT>` with read-only GitHub authentication. Derive the context and App ID outside candidate control; do not take the expected ID from the observed response. Verify the exact single required check entry and App ID (context names alone are not provenance), strict status checks, enforced administrators, explicitly disabled force push/deletion, required PRs and explicitly empty bypass actor lists. Missing or ambiguous API data blocks, including when GitHub omits bypass details. This reports classic branch protection only; separately inspect active rulesets and their bypass actors, independent verifier ownership, app permissions/check creation identity and actual merge denial tests. A matching diagnostic is not an approval, migration, or required status check. Existing ordinary and strict gates are unchanged. No policy activation, external App creation or settings mutation. Reference: https://docs.github.com/en/rest/branches/branch-protection (app_id: "The ID of the GitHub App that must provide this check."). Two synthetic development tests pending CI.


## 2026-12-04 — owner-directed simplification of development governance (current operational policy)

The sole owner explicitly cancels the P17 independent Owner App/signature/ledger deployment and mandatory human document receipts for operational development. Earlier DG shadow proposals and authorizations are historical, not active release prerequisites. Retain their code, tests, evidence and historical receipts; do not manufacture or refresh receipts. Ordinary document CI and Graphify publication now invoke `--operational-check`. Only exact stale-document receipt findings are advisory; the raw legacy errors and pending states stay in the report, with separate operational errors and review advisories. Missing sources, invalid references, broken links, evidence integrity, deletion safety, invalid graph and other actual audit failures still block. `--check` remains the original legacy audit, and `--final` retains its unchanged research acceptance criteria. Strict research is run explicitly using workflow_dispatch research_final=true or a non-draft PR labeled research-final, not inferred from an operational CI pass. N2/N3 remain IN_PROGRESS and NF NOT_STARTED. Existing application RBAC, transactions, data security, functional/CI tests, research thresholds and frozen evidence are unchanged. No new Owner App, signer, protected ledger, or signing action is required for an ordinary operational release. Verify the exact candidate's full CI, publish Graphify through the existing bounded publisher, and check actual deployment after merge. No approval or successful new-head test is claimed by this policy change.
