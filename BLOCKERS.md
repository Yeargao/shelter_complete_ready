# Active blockers — BIFOR v1.1 candidate

### 2026-12-05 — Native browser failure and repair
- Exact source f13ff3123d3d677cc7d26526e201c8c19b537d62, run 47531722743 job 145710190444: real data, XGBoost, official f(2) digest and 240-vector/80-query native stages passed; indexed DB artifact 15937567877 (3961405 bytes). Browser test failed 7 subtests at Playwright get_by_alt_text partial matching `候選比對照片 1` also matched image IDs 139 and 110 (strict mode violation). API portions after subtests completed, but overall job FAILED; no seven-width pass. Fix exact locator and assert a unique visible image with exact returned src, retain all widths, gate success print on full width coverage. Trigger native workflow on test changes. New exact-head CI pending. Prior contract run 47531722731 job 145710190371 passed 39+4+4+7=54 tests; fixture browser 145710190034 passed. No paid calls.
- Read-only provider inspection: Render production shelter-backend is free, autoDeploy main, build `pip install -r backend/requirements.txt`; last live commit 873d8343da474c24ca4aee100425b1e5b371520c. Staging is a separate older branch, free and manual deploy. Vercel shelter-complete-ready production READY at same main SHA. No deployment changes. Render Free local SQLite/uploads are lost on restart, redeploy or idle spin-down (https://render.com/docs/free); persistent disk requires paid service. Current service cannot satisfy persistent-write requirements with local SQLite; no paid resource changes authorized. Upstream BIFOR GitHub metadata MIT code license; official dataset website states `All the datasets cited here are licensed under the Creative Commons Attribution 4.0 International license.` The separately downloaded weights are not expressly covered by that sentence. Kaggle competition terms allow academic and other noncommercial use of competition data; live deployment rights still not positively established. Preserve release gate.

### 2026-12-05 22:35 Asia/Taipei — official native source success; app acceptance continuation
- Exact source d4696df077ff53a92ec7e008f92d1ff7809126d9, acquisition 47530786598/job 145707283126: both official archives verified, 59 Sibetan + 21 YT test labels, 240 source photos, actual native XGBoost 80/80, official f(2) checkpoint SHA-256 cceb7c464ab6fe7346a8627fabf3452fce1d3815a7d95f17fcb279036452b08c, actual BIFOR 240 embeddings / 80 dogs / 80 Top-5 functional queries, gallery digest aa0f0a7bce76909b410d5d3d0e290ccede859d92b7845d329829b8b2cc2d682a. Source archive audit: Sibetan 1753 unique photos (2 same-identity duplicates deduplicated), YT 27036 unique photos, no invalid crops. Artifact 15937136912 is the unindexed DB; artifact 15937157080 native coverage. No model accuracy claim. Source Graphify metadata d4696df0 vs generated HEAD ab179f4f48750d3c3b3dd98977588cfb2fd70555: 258 generated-only paths, no code delta. Consulted frontend-backend-api and transaction-safety indexes, actual main, intake, index, adoption, browser and scheduling routes; retrieval timing and tokens unknown. No paid API.
- New native app acceptance uses a disposable copy of the real 80-dog indexed seed, actual FastAPI + Vite + actual model weights, seven widths for both interfaces, 16 questionnaire combinations, real RBAC, exact-photo duplicate refusal, active existing identity idempotency, two concurrent stale checks, care report and resource totals. Preserve baseline seed and original tracked DB bytes. Upload indexed database as separate short-lived CC BY attributed artifact; no checkpoint bytes or mutation of source seed. Startup must not copy original roster into missing independent showcase path. Native app CI pending; deployment license and independent cross-dataset identity review remain separate blockers.

Current scope: original source acquisition, isolated 80-row seed and native model functional coverage resolved; earlier acquisition failures and Austin mapping blockers below are historical or apply only to the original roster, not to the separately authorized synthetic showcase. Full application CI, cross-dataset biological identity review, deployment rights and production release remain open.

- New 80-dog source scope: Sibetan archive and f(2) checkpoint recovered from owner upload; 223 tracklets map to 59 source identities, not 223 dogs. Need actual YT-BB-Dog archive for remaining identities (official download available, local DNS inaccessible), exact cross-source review and full 80-row import, shared-model DB, photo persistence/index refresh and deployment-rights verification. Partial audit is not a complete roster. Preserve original 162 records and histories.
- BIFOR-B01: official f(2) weight digest/license, legitimate same-dog gallery/query and open-set evaluation missing. No identity quality claims.
- BIFOR-B12: verified actual Austin composite join 0/80 active (3 unique inactive only). Age cannot be recovered from current tracked CSV by this method. T04 two-model baseline: adoption 72 BLOCKED/8 N/A, BIFOR 63 BLOCKED/17 N/A. Historical initial DB may provide provenance leads, not automatic mapping. Native model-only isolated mode fixture/HTTP passed; no accepted real current profile. Need further source reconciliation or separately isolated demo simulation per spec, no false medical claims.
- BIFOR-B11: actual roster lacks age/photo and approved breed mapping/eligibility. Tracked Austin source does not directly match population counts; unique composite match is only a provenance candidate. Showcase model-only adapter now candidate; no fabricated data, no production activation. Actual source reconciliation, native CI, precise candidate photo storage/gallery and independently verified all-model READY remain pending.
- BIFOR-B10: owner identifies GitHub as data source. Main contains tracked showcase DB and native XGBoost archive. Current demo roster and separately held-out private historical data are distinct; read-only inventory pending. User-provided BIFOR f(2)/Sibetan successfully tested locally; full official protocol, deployment rights and source identity-to-demo mapping still pending.
- BIFOR-B09: source 6561f0e BIFOR contract 33/33 and isolated actual-app seven-width browser passed. Bot graph head 1766cef again action_required; record evidence and normal exact-head checks. Actual private photo storage and gallery expansion, real official weights and original 80 dataset, adoption activation still blocked. Official data page specifies CC BY 4.0 for datasets only; local archive DNS failure.
- BIFOR-B08: prior checkpoint 544c5481 all 14 workflows passed. New isolated UI and browser fixture pending current-head CI; exact matched-photo preview, durable query photo storage and continuous gallery update still missing. Actual data/official weights remain blocked.
- BIFOR-B07: exact 7ed863eb isolated BIFOR HTTP contract passed 33/33, including six new fixture HTTP tests; current generated-only head 594db7f1 triggered 14 action_required workflows. Evidence-only update triggers standard latest-head validation, no skip CI or bypass. Full app/browser/real-model acceptance still pending.
- BIFOR-B06: generated bot HEAD returned action_required for all 13 workflows, no jobs for BIFOR; prior three BIFOR source runs passed. Latest source CI pending; do not bypass required checks.
- BIFOR-B02: transaction core is isolated; needs real gallery revision, server RBAC/HTTP integration and existing intake writer, UI and concurrency/E2E evidence. Do not bypass checks.
- BIFOR-B03: original 80 animal IDs and authorized database absent; two-model read-only audit intentionally cannot certify full coverage. Do not mutate or replace existing data.
- BIFOR-B04: adoption runtime needs trusted isolated data/manifest or independently accepted adapter. Do not remove existing isolation or clinical eligibility protection.
- BIFOR-B05: exact-head CI and Graphify pending; no production merge or deploy.

---

# Active blockers — 2026-12-05 model-only publication

- ASP-B06: PR23 document consistency 47511135951 failed `active PR mismatch`; checkpoint corrected to actual PR23. No other document-integrity failure identified; research-review advisories remain. Exact-head re-verification pending.
- ASP-B05: model-only archive bytes verified; new branch commit, independent loading, split private bundle and exact-head CI must be verified before authorized main release. Real API activation still requires separately authorized isolated DB and private demo/golden manifest, or an independently accepted real-data adapter with staff eligibility. No original data uploaded or production DB changed; commercial rights not inferred.
- ASP-B04: fc030108 care workflow failed due to missing SciPy in broad discovery; optional dependency install moved after original cold-start gate. New enabled browser fixture added; current exact-head outcome pending. Prior new adoption fixture CI passed, not real data release.
- ASP-B03: private real XGBoost bundle and 80 historical profiles available locally; public repository must not receive competition data or unapproved derived model. Confirm deployment and distribution rights, permitted private artifact delivery and Render isolated DB configuration; no production data writes. Exact-head CI/browser and deployment status pending. Historical ASP-B01/B02 below superseded for local data/training/isolated router, not for real-world mapping/clinical eligibility or full deployment.

- ASP-B01: PetFinder.my original competition labeled data, terms, exact source bytes and paper full text unavailable/unverified; do not fabricate adoption outcomes or claim exact reproduction. Need actual feature mapping and grouped data split.
- ASP-B02: candidate policy not mounted; need verified clinical adapter and adoption eligibility source, trained model and score invalidation, 80 demo records, API/UI and regressions. Unknowns require review. Baseline e5ce51d all 13 workflows action_required; no new pass claimed. Prior synthetic return-risk items below are historical, not new objectives.

- SYN-B01: synthetic generator/schema/training candidate and CI added; actual exact-head execution, model metrics, artifact verification and complete migration pending. Private source not required for the new user-authorized synthetic scope. Original source cannot be claimed reproduced; 403 remains historical evidence (47488998759 job 145577176923).
- SYN-B02: isolated transactional 80-dog import, new runtime bundle loading, questionnaire/API, explanation, safety review, regression and deployment not yet accepted. Existing PetMatch runtime remains until replacement. No main merge or preview policy change.

- DAS-B01: original Kaggle event CSV, dictionary, version and license not verified. Local DNS blocks Kaggle and GitHub clone. Public notebook confirms reported 42,000 x 32, not original bytes. Audit candidate does not approve training or redistribution. Verify exact field meanings, values, IDs, missingness and source hash before mapping.
- DAS-B04: remote CI execution resumed on de0bdd3; legacy PetMatch passed, not new model. New public-download audit job attempts source acquisition without credentials, uploads no CSV or derived artifacts. License review remains outstanding even if download succeeds.
- DAS-B02: baseline 1dbec707 PR #21 all 13 workflows action_required (adoption run 47472121599). Cause not established; no CI bypass. Training, DB, API/UI replacement, SHAP, regression and Graphify remain unaccepted.
- DAS-B03: active deployment policy permits main-only native deployment and prohibits enabling previews. No branch preview or main merge authorized under current scope.

- A-B01: full paper received; five clusters and 14 factors confirmed. Original human thresholds, exact cosine vectors, XGBoost parameters, Table 1/Fig.6 discrepancy and original model still unresolved.
- A-B02: 14-factor coverage calculation establishes 126 complete vectors at >=80% item coverage (230 at >=75%); actual Python dry-run and model inference still unverified. No synthetic behavior imputation or DB import.
- A-B04: 464dd4d care backend CI 47396821082 failed due to FastAPI telemetry get_logger TypeError; previous PR20 used opentelemetry-api 1.45.3, current 1.46.0. Restore previous known version via shared constraint; re-test all exact-head workflows. Frontend job passed; no HTTP success yet.
- A-B05: latest generated head 2e68d3e returned 12/12 action_required with no jobs for care workflow; remote test execution blocked, precise account cause unconfirmed. Local DNS prevents source downloads. Do not bypass.
- A-B06: generalized dog training and isolated fresh demo import code added; exact raw training file, true training/holdout metrics, 80 external predictions, actual care initialization and human classifier still unverified. Inferred cluster label mapping must be evaluated against Table 1; no claimed original weights.
- A-B03: training source files/license details, compatible bundle, training and inference, questionnaire, isolated transactional import, 80 dogs, UI accessibility and exact-head CI remain unaccepted. Current page/API fail closed. No production release.

---

# Active blockers — 2026-12-04 scheduling UI and employee dialogs

- Prior HEAD 2ad2f12ac088f5b642c4b83a3fb46dbae7ac0d99: four failing workflows (Graphify, document consistency, isolated browser, reversible care). Scoped corrections committed for checkpoint, dialog centering and isolated chat schema. New exact-head build and full regression evidence pending; no new test pass claimed.
- Head 99218860d26696e0009bb70139f22139c9525980 passed 11/12 workflows (including N3, Graphify, document consistency, care regression). Browser run 47349384794 failed 14 geometry subtests with uniform +12px vertical offset. Scoped specificity repair addresses inherited sibling margin; new CI pending. Fresh graph artifact for prior head 15850351401, not proof of new-head acceptance. No fabricated review receipt.
- Production merge/deployment requires exact-head required checks and PR-specific authorization per repository governance.

---

# Current blockers — offline feature integration, 2026-12-04

Historical blockers below are preserved; previous offline Git/network blockers for the integrated source have been resolved by exact Git blob reconstruction through the connector.

| ID | Current unresolved item |
|---|---|
| B-LR-01 | Exact branch integration must pass all existing CI, including real solver and browser; no offline acceptance substitution. |
| B-LR-02 | Full T01–T14 independent solver/constraint/quality and paired workload acceptance, including true CP-SAT, remains unverified. |
| B-LR-03 | Confirm employee settings/leave and replan behavior in the real staging build, mobile device and all responsive widths; verify production Vercel revision independently (403 access). |
| B-LR-04 | Rebuild and publish Graphify through the existing publisher for the actual new source. |
| B-DL-01 | DLMS is already integrated; real semantic truth, long-term workflow/cost research, full history, physical power-loss and noncooperative visibility remain unverified. Strict research gates unchanged. |
| B-DOC-01 | Review new dependency coverage, current authority references and existing research receipts separately; no fabricated review or deletion. |

---


## 2026-12-04 Asia/Taipei — P17 exact-source operational CI and reviewer handoff

Tested source: `9e143cbb978ceaa5dc8111740973e8b41bdb690b` (not a later evidence-only commit). All 12 PR workflows finished, 10 success / 2 failure. The prior browser syntax error is resolved. This is a scoped operational regression result, not full requirements, research, publication or release acceptance.

- [Care 47147612077/job 144399876074](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47147612077/job/144399876074): 116/116 weekly tests in 56.550s; all six P17 impact cases passed, including future skill scope, new staff, leave capacity, fragmented/unknown intervals, manual repair preserving unrelated conflicts, default-vs-override and concurrent confirmation. Frontend build/unit job 144399876493 passed. Actual markers: P17_IMPACT_CANDIDATE_DEV fragmented_rejected=1 unknown_not_certified=1 manual_repair=1 unrelated_conflict_retained=1 solver_calls=0; P17_IMPACT_CONCURRENT_DEV one_commit=1 one_stale=1 event_once=1 assignments_preserved=1; P17_IMPACT_OVERRIDE_DEV default_zero=1 override_preserved=1 legacy_rejection=1 readonly=1.
- [Browser 47147612188/job 144400012152](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47147612188/job/144400012152): 39/39 in 255.548s. P17_CHAT_STATUS_DEV cancelled=1 stale_rejected=1 applied_verified=1 no_model_attempts=1. All four P17_REFLOW_DEV regions (plain_long_answer, schedule_card, staff_impact_preview, persistent_conflicts) passed all seven widths 320/360/390/768/1024/1280/1440; 28 region-width checks, no horizontal overflow and focus preserved under those checks. Actual browser conflict reload/restore and schedule handoff passed.
- [N3 47147611864/job 144399876566](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47147611864/job/144399876566): 98 initial page/overlay pairs, after overflow 0, small-target diagnostic 0, axe unique page-rule-selector 0 and page errors 0; 585 incomplete observations, all located, not independently resolved. Navigation median 791.665 to 827.875ms is diagnostic, not a performance improvement claim. Paired drag job 144399876138 passed.
- Other successful workflows: chat agent 47147611547; natural-language baseline 47147613135; hybrid 47147611524; research regression 47147611584; amendment 47147611854; semantic pilot 47147611550; read-only Vercel deployment gate 47147611689. No actual production deployment established.
- [Document 47147611822/job 144399875892](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47147611822/job/144399875892) and [Graphify 47147611834/job 144399875961](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47147611834/job/144399875961) failed only four ordinary critical reviews: semantic, care, n3, amendment. invalid_references=[], unmapped_changed_source=[], coverage_reviewed=false. Fresh graph fingerprint f9c57cf4c0b05943f9ed0912d0266a90dfe79130efc9cb2a068b9998b8c14582; 178 files, 3187 nodes, 7564 edges; 32/32 symbol and 7/10 related before/after, regressions=[]; graph artifact [15747906452](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47147611834/artifacts/15747906452), fresh registry [15747521808](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47147611834/artifacts/15747521808). Publish job 144400426719 skipped. Committed graph still bb45bd1, not fresh.
- Original P17 GUI and supplemental B/C/D specifications re-read. Stage 2 manual scope remains excluded. Actual seven-width reflow is not complete per-state contrast or physical/screen-reader certification; 585 incomplete observations remain unreviewed. No full independent workload/latency and all composite-delta equivalence coverage. Unknown network result, every failure/quality branch, and full requirements matrix still not independently certified. Keep N2/N3 IN_PROGRESS and NF NOT_STARTED. No production release authorization, merge, paid model or production data change.
- Graphify-first: committed graph bb45bd1..9e143cbb978ceaa5dc8111740973e8b41bdb690b compare 218 paths including 199 generated paths; P17 base ec7dfe5..9e143cbb978ceaa5dc8111740973e8b41bdb690b diff 18 files, nine runtime/test paths, nine docs. Stale committed transaction-safety and browser-acceptance topic leads consulted, fresh artifact verified and exact CI logs inspected. Retrieval counts/time/tokens not fully instrumented, null. No runtime, test, workflow, or receipt modification for this handoff.

### Required maintainer action — actual audit identifiers, not review receipts

Existing recorded receipt-write restriction remains. These hashes are observations from the fresh exact-source audit only, not an attestation or permission to mark reviewed. Review actual affected source, docs, and remaining limitations before recording any authorized receipt; re-read the latest audit after any change.

| Group | Source fingerprint | Document blob |
|---|---|---|
| semantic | e59e08621e3d395e30483bd66337ddcf8cc0afefd7224eb5399c0ac5f2b26070 | a30f135e510513933888cc273540a6151ba9bf27 |
| care | 9987d780bf727bf9cb8e4496846769be4a8f94e67bfee4d19192d86e3b857610 | 87d3e3171b3e81ee06070c6fa41e577cc7f53827 |
| n3 | 5f7df595aa435b0b534a963a02e2fb51003eec513ad462575135e5b1c81e698f | 0b2da390ba3ea8029db0e99f89b4f009955d51c6 |
| amendment | 3fca4ec78ea892086edc3bb7bab9278b2e447dd5039eae5153993cf7c68e71e7 | fb38b1f9a7c256dfddb4c11b947e421114bfce95 |

Review semantic: typed preview dates/strategy and manager-only shared projection, no new parser/model/registry semantics, actual cancel/stale/apply response evidence. Care: read-only transaction and candidate gaps, daily overrides, version-bound staff/shift confirmation and existing trigger, existing start/placement hard constraints, history preservation. N3: exact new-state browser reflow and confirmed feedback, limitations above. Amendment: no change to clinical/amendment writer, authority, frozen contract or historical data; shared scheduling boundary only. No independent formal approval claimed.

Existing Graphify publisher builds and publishes on improve/**, not current p17/gui-local-rescheduling. The available GitHub connector has no branch rename or workflow dispatch operation; do not create a duplicate PR, alter publisher allowlist without approved scope, or manually publish around the ordinary document gate. Maintainer must resolve branch/publisher arrangement under existing authorization, keep exact source verification and normal non-force publication, then verify fresh committed index and final exact-head CI. No draft change or deployment. This evidence-only update does not constitute new exact-head CI acceptance.



### P17 continuation — exact source 76ce4871 (2026-12-03 UTC)
- All 12 PR workflows completed: 10 success, 2 failure. Browser [47144072872/job 144387138709](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47144072872/job/144387138709): Ran 38 tests in 239.746s, OK, including exact resource-conflict ID disappearance and real API verification, original schedule handoff and last GUI apply regression. N3 [47144072826/job 144387138054](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47144072826/job/144387138054): 98 pairs, candidate overflow/small targets/axe violations/page errors 0; 585 incomplete nodes located; drag success. Other functional workflows success, including care 47144072827. No physical device or spoken assistive technology certification.
- Document 47144072802 and Graphify 47144072887 failed four source-bound reviews semantic/care/n3/amendment; no invalid references or unmapped sources. Graph static locator 32/32 and related 7/10, no regression; publication not established. Existing recorded receipt-write restriction and improve/** publisher branch condition remain. No bypass or merge.
- Follow-on implementation addresses D-03 incomplete occupied interval evidence: remaining capacity is not a confirmed free slot when an existing assignment has no valid interval; expose unknown_time_days, keep valid compatible days separate. Added deterministic HTTP tests for fragmented time, unknown time, manual repair preserving unrelated conflicts, scoped/full agreement, daily overrides vs default zero, legacy 409 rejection and concurrent staff CAS. New source and exact CI pending; do not infer pass from prior evidence. No paid calls or release authorization.

## 2026-12-03 — P17 supplement final acceptance

- Four source-bound critical reviews (semantic, care, n3, amendment) failed at 8d5886d1e8c598a4dc9c4f4659648f3f44b7ad73; document run 47141938968, Graphify 47141938199. No unmapped source/invalid references. Four managed docs updated to actual source scope; current fingerprint/blob pairs must be taken from latest audit after doc changes. Existing receipt-write restriction remains; do not forge or bypass.
- Graphify valid fresh artifact 15742929617 (178 files, ec3f80afd7bec133d07b5b9742deb68238db1e614c501bb086df3c74774ab211) is not published. Existing improve/** publisher policy excludes p17/gui-local-rescheduling. Resolve with authorized maintainer without changing gate semantics; no PR replacement or manual generated bypass.
- Current browser 47141938313 and 7-width N3 47141938122 pending at capture; full B/C/D/X state/edge/width and independent assistive/physical/performance verification not established. Candidate analysis scope excludes historical assigned work; existing revision digest remains conservative/full existing tables. No new direct factual report/clinical policy, risk threshold or model tool. No PR17 merge/release authorization or strict research completion.

## 2026-12-03 — PR #17 GUI final acceptance

- BLOCKED: exact 31d1b66063f12054e06efc368e43ffefc4f283da Graphify 47131857676/job 144343419857 fresh build passed, but ordinary audit reports critical document requires review: semantic, n3, amendment; invalid_references=[], unmapped_changed_source=[]. Prior b12e23068b6b786f5e418eb91178da409dd8a399 ordinary document/Graphify same three errors; previous active branch/PR mismatch resolved. Three authoritative docs now reconcile the actual changed source; authorized maintainer must record current source-bound receipts after real review, using the latest registry after document commit. Prior recorded receipt-write restriction remains; do not bypass via another route or refresh receipts just to pass. No change to gate, source coverage or frozen assets.
- BLOCKED: graphify-index.yml push/build/publish is scoped to main and improve/** (PR builds permitted for same-repo PRs). This PR head p17/gui-local-rescheduling is outside the publication branch pattern. Fresh artifact 15736745319 is not the committed index. Resolve via maintainer-approved branch/publisher arrangement without weakening ordinary document gate; no generated manual bypass or duplicate PR.
- Pending: exact new browser/mobile real apply/stale test and remaining CI; no P17 independent manual device/screen-reader evidence, no strict research completion. No release authorization for PR17.



## 2026-12-03 — PR16 gate-only continuation

- Exact afc2b15685e24da0d7586cee11e4d104646a3db2: 12/12 PR workflows ended 10 success/2 failure. Chat 47099410971/backend 144228902317 success (123 tests in 11.922s; CORE_KNOWLEDGE_TRANSITIONS_DEV public_outcomes=28 matched=58 abstained=8 slash_equivalents=2 roles=2 model_calls=0 db_unchanged=1). N3 47099410812/responsive 144228901951 success: 98 pairs, zero candidate overflow/small-target/axe violations/page errors; manual-review inventory 563/563 baseline and 613/613 candidate located, zero unlocated; no manual conformance. Research 47099411047 success. Document 47099410931/job 144228918689 and Graphify 47099410926/job 144228903009 actually report six source-bound review errors AND duplicate active checkpoint field: Active branch. Fix only the duplicate prose label (preserve its content and canonical active fields); no receipt, gate, workflow, runtime, corpus or acceptance change. User requests only these two gates next. Fresh build fingerprint db11f491ef13b54d92e771f824ba33542e502f35734216eddbce6d11902bec8f, 176 files/3093 nodes/7350 edges, 32/32 symbol and 7/10 related both before/after; publish skipped. Committed graph still bde1b382; compare to afc2b15 ahead 108, 248 changed paths including generated/doc files; stale workflow-graph topic as navigation, actual active_state validator and both workflows inspected. Retrieval cumulative lines/tokens/time null. Six formal reviews still require authorized maintainer; no override of earlier receipt-write restriction. No main merge or new provider deployment.


## 2026-12-03 — T01 diagnostic recovery and extraction correction

- New retrieval group requires review after workflow change, so current ordinary critical errors are semantic, care, retrieval, sync, n3, amendment (9a510ab3). Re-read the latest artifacts after any further source change; older fingerprint/blob pairs are not current. Full strict research remains blocked by other pending groups, coverage, independent labels, policies, budget and duration evidence. The 32-case locator benchmark still misses case 31 and hits only 4/10 related-file leads; no new regression, not a proof of perfect indexing. Actual graph publication requires ordinary gate success. No receipt writes or bypass.


## 2026-12-03 — T01 content reconciliation and remaining external review

Actual source review found a stale skip-CI claim in DOCUMENT_SYNC.md and incomplete descriptions of typed plans, API previews and UI handoff. Corrected these descriptions in the authoritative documents, without modifying the review file or any gate. GitHub connector reports repository admin/push rights, which do not override the previously recorded tool restriction on writing receipts. The authorized maintainer must complete source-bound review using the *new* audit fingerprints/document blobs and dispatch the branch Graphify workflow if no push run occurs. Direct local git ls-remote returned `Could not resolve host: github.com`; gh not installed. No formal independent certification or T02 advancement.


## 2026-12-03 — sequential T01 blocker (PR #16)

- Latest exact source d769959b1686823696ae1f6ec98197bb8d6295fa: document 47034613914 / job 144007570852 and Graphify 47034614082 / job 144007576763 fail with critical document requires review: semantic, care, sync, n3, amendment. Graphify build/freshness succeeded; publish skipped. Prior supplied recovery specification records an earlier receipt-write security restriction; do not bypass via another route or claim a completed content/independent review. Authorized maintainer must inspect actual code and document scope, record matching receipts, then check new CI and graph publication. Registry artifacts 15685432896 and 15684919198. Local git DNS failed; gh absent. No new receipt or waiver written. All twelve requirements still PARTIAL; final gate and PR16 release remain open.


## 2026-12-03 — PR #16 continuation: transaction, typed plans and paired evaluation

- Full-scope completion is not established: independent blind labels and family split, full cross-service stable rule/dirty scope registry, broader typed dependency DAG, full trace/slot coverage, scalable disruption/fallback/timeout and uncertainty workloads, trusted actual clinical durations and clinical priority authorization remain missing. O-E remains bounded grammar and H-E remains approved runtime guidance, not an arbitrary external corpus. No real-model budget authorization or reconciled ledger; no paid calls. Five critical source-bound reviews require actual authorized review; index publication and final exact-head CI not accepted. PR #16 remains draft; release authorization absent.
- Source candidate bc2d7751475f62edb3ba8829ab758320945b184f; latest runs queued at capture (care 47034396463, chat 47034396488, document 47034396462, Graphify 47034396519). Do not equate earlier passing tests with current-head acceptance. All twelve full-scope requirements remain PARTIAL; production release remains unauthorized.


## 2026-12-03 — PR #16 natural-language schedule and shelter knowledge

- O-E bounded literal parser and live solver preview/apply/cancel implemented; independent natural-language event families, broad multi-constraint semantics, measured multi-scale local/global quality and policy approval remain open. Current explicit default is coverage-first/local with global fallback; no automatic shift or placement edits. H-E retrieves runtime authority only; no approved external SOP/document corpus or independent question/answer relevance and citation gold set; not a general RAG or clinical advisor. Both remain PARTIAL at full-scope acceptance.
- Original ten remain PARTIAL: full invariant/preflight/fault coverage, cross-domain gold graph, typed multi-step writes, independent clarification/trace coverage, paired optimization/actual duration source remain incomplete. Five critical document groups (semantic, care, sync, n3, amendment) required actual review on 3ee423c5. No fabricated receipt or waiver. Current Graphify build evidence does not equal published fresh index. Draft, no PR16 production authorization or paid model run.


## 2026-12-03 — remaining PR #16 acceptance

- Administrative correction preview regression passed on 476ebb0d; still need full cross-operation preflight and fault/concurrency coverage. No change to existing authority or legacy medical semantics. Broader typed dependent writes, trace fidelity, complete slot provenance, independent gold/held-out families and measured real duration/large paired experiments remain incomplete. Document/Graphify remain failed; actual reviewer action needed, no fabricated receipt or waiver. No PR16 release authorization.


## 2026-12-03 — PR #16 measured continuation

- S-A independent incremental/full oracle verified all 12 existing health-review IDs, not all cross-service transaction invariants. G-A collision regression verified, but no independently annotated cross-domain graph set. O-A exact vectors verified; default urgent policy remains unapproved, need larger paired experiments. O-B one true local pair and one all-affected fallback observed; no generalized speed claim. O-D duration data still unavailable; S-B/S-C require remaining administrative preview/fault/generated transition coverage; H-A/H-C/H-D require broader typed planning, trace fidelity, independent slot and clarification evaluation.
- Exact-source c92abd89 document and Graphify workflows failed; previous b66b96a fresh graph audit required actual semantic/care/sync/amendment review. No forged review receipts, no gate bypass. Independent blind labels, real-model budget/authority, clinical policy and PR16 production-release authorization absent. PR remains draft, no main change or deployment.


## 2026-12-03 — PR #16 continuation

- All ten new requirements remain PARTIAL; current operational regression successes are not whole-scope research acceptance. Need full cross-service invariant map and generated transition coverage/shrinking, direct report/admin preflight coverage, annotated graph gold labels and upstream/downstream cross-domain query, dependent execution and slot provenance, trace completeness/redaction/latency, independent family-split paired clarification evaluation, solver vector/bounds/multi-scale results, measured local acceptance/quality and uncertainty experiments.
- Original weekly coverage-first regression conflicts with urgent-first policy. Preserve existing default; expose explicit opt-in; clinical policy decision not invented. Actual clinical time samples unavailable: synthetic evidence only, no production reservation changes.
- Local GitHub clone DNS/gh/OR-Tools unavailable; remote connector + Actions used. Document/Graphify failures on c32915a6 are stale receipt synchronization, not waived. Independent blind data, live model authority, and PR16 release authorization absent. No main merge or provider release.



## 2026-12-03 — Draft PR #16 core architecture candidate

- Ten-item implementation is incomplete (matrix: S-B/S-C/G-A/H-C/O-A partial; S-A/H-A/H-D/O-B/O-D not started). No new requirement accepted. Remaining cross-service invariant/preflight work, model-based/fault coverage, cross-domain dependency coverage, typed planner, clarification policy, local solver and uncertainty assessment remain open.
- Four new tests have no verified execution result; baseline main 12/12 is historical for this candidate. Need current exact-head Actions results, refreshed Graphify and scope-specific document review receipts. Local clone failed DNS, gh and OR-Tools unavailable. New review receipts cannot be fabricated. Independent ground truth, paired baselines and research metrics not measured; real model remains outside current budget authorization.
- PR #16 remains Draft; no PR-specific production-release authorization, and prior PR #14 authority does not transfer. PR #15 independent and untouched. No production DB, external notification, deployment, force push or CI bypass initiated by this work.


## 2026-12-01 — PR #14 operational release boundary

- Current source Graphify and staff undo regression passed; exact release head CI still required. User authorized operational merge; independent N2/N3 research acceptance not authorized as passed.
- External scheduler and shared historical reversal internals remain unverified; retain instead of deleting. Vercel team API returned 403 and Render workspace not selected; provider GitHub status and read-only public health are fallback evidence.


## 2026-12-01 — PR #14 additional retired demo assets

- Exact-head CI and generated Graphify publication remain pending for second cleanup batch. Prior source 21ba656c passed document consistency and Graphify build; PR event publish skipped. External scheduler/provider verification unavailable. Smart monitor no-op and shared withdrawal/recovery internals remain blocked pending direct external/use-path evidence.


## 2026-12-01 — PR #14 retired-asset removal

- PR #14 exact-head CI and regenerated Graphify publication pending; first source document and Graphify checks failed on three stale review receipts; document check also detected active PR mismatch. No acceptance waiver.
- Remaining external CLI/scheduler consumers, reset/historical reversal boundaries, and whole-repository exclusive asset audit unresolved. GitHub code search returned false negatives; no local clone due DNS. Preserve unverified/shared assets until evidence supports deletion.

## 2026-12-01 — final governance evidence boundary

- npm lock mismatch resolved using actual npm diff; source 8cb81b3 frontend job passed npm ci, reconciliation, build, static regression. Source workflow snapshot recorded in PROGRESS; generated-only 294d88c 12 action_required, sample zero jobs. Evidence-only head requires CI; do not conflate source and exact-head evidence.
- Graphify paired static result 31/32 and 4/10 both, no regression; one symbol and six expected related leads missed, genuine AI/token/answer evaluation unavailable. No claim of efficiency improvement.
- Strict document diagnostic exit 1: N2/N3 independent verification not complete; eight managed reviews, impact coverage and protected change review outstanding. User requested no main merge; do not mark research verified or create production-release authorization. Detailed branch protection endpoint 403, branch metadata reports protected=false, ruleset unavailable. Independent manual WCAG/real Gemini/external compatibility evidence and protected assets remain. Keep Draft; no production access or deployment.

## 2026-12-01 — npm lock reconciliation / strict gate

- 6a60af3 npm ci passed; npm-generated metadata-only diff caused consistency failure. Apply exact npm output and rerun, do not remove validation.
- Static paired retrieval 31/32 each and four selected related hits each, zero regressions; full real AI answer/token/time evaluation unavailable. Strict diagnostic exit 1: N2/N3 unverified, managed reviews, changed-source coverage and protected review pending. No authorized waiver. Main branch API protected=false but detailed protection endpoint 403, ruleset endpoint unavailable.

## 2026-12-01 — dependency cleanup / premerge checkpoint

- Previous b2c389d 12/12 workflow success. New candidate requires lock reconciliation, all regression CI and Graphify rebuild. Do not treat earlier results as latest acceptance.
- Remaining unknown external consumers of legacy CLI/compatibility APIs and protected research artifacts retained. Original source and frozen contracts preserved; no DB drops or migrations altered.
- Strict research N2/N3 and independent document/coverage reviews remain incomplete; local GitHub DNS/gh unavailable and branch protection not verified. No authorization to waive research gate or merge main. Record actual final diagnostic, no production or paid calls.

## 2026-12-01 — retirement CI follow-up

- 461f3a78 backend regression passed. Frontend build passed but newly re-enabled static legacy regression failed on obsolete exact naked div assertion; candidate test now checks completed-report branch plus both current actions and actual amendment API. Retest required.
- Remaining npm candidate packages require validated lockfile regeneration, configuration and runtime dependency review; none removed based on absence of lexical references alone. N3 historical replay, latest-source CI and strict research acceptance pending.

## 2026-12-01 — third governance increment

- Prior operational source 2f3c302 now 12/12 workflow success (N3 46487688456 and research 46487688644 included). Generated-only f749848 still action_required for all 12 PR runs; no job in sampled run 46487901435. No approval capability confirmed. New source CI pending.
- Historical ML retirement implemented in candidate, not deployed. The protected model/data assets and legacy offline code are still tracked, so repository-size reduction is limited; actual current no-ML runtime, historical replay and seven-width browser checks pending. External direct clients receive 410 after authentication, not replacement predictions.
- Independent final documentation/research acceptance, all other optional/deprecated dependency or CLI paths, duplicate docs and full LOC/build/AI retrieval cost evidence still unresolved. No production access, paid calls or merging.

## 2026-12-01 governance second increment (Draft PR #13)

- GOV-B01 PARTIAL: full tracked file and size inventory obtained through untruncated Git Tree API despite local DNS/gh failure. Full LOC, install/build and AI retrieval metrics remain unmeasured.
- GOV-B02 OPEN: LightGBM, CatBoost, legacy model evaluation and rule-based prediction APIs still require an explicit runtime/archival boundary, current tests and external consumer checks. No protected research data/model deleted. The old evaluation page remains directly reachable and N3 browser capture requires its heading; do not delete a test to hide loss of a protected function. Retired smart_monitor CLI external caller unknown.
- GOV-B03 PARTIAL: root README navigation added, generic correction guidance corrected, relevant authority documents updated. All eight independent document reviews remain pending. Fresh Graphify required for this source revision.
- GOV-B04 OPEN: previous doc-only CI passed, new exact-head CI and graph rebuild pending. No direct production access or deployment. No current merge authorization.

## 2026-12-01 repository governance blockers (Draft PR #13)

- GOV-B01 OPEN: local git ls-remote failed with DNS resolution; gh CLI absent. GitHub connector reads/writes work but not complete git tree inventory or local test execution. Obtain CI/checkout tracked manifest and baseline statistics; do not equate 186 indexed source files with all tracked files.
- GOV-B02 OPEN: LightGBM runtime consumers include backend/stage2_service.py hazard_bundle/animal_probabilities/resource_forecast/metrics_report, backend/main.py risk/forecast/evaluation routes and frontend evaluation. stage2_training/* and models/* are protected by authority map. User identifies LightGBM as non-core; retirement requires verified API/UI/forecast replacement or explicit scope retirement, external consumer and CI checks, and preservation of research evidence. No deletion or dependency removal yet.
- GOV-B03 OPEN: root README.md lookup 404; identify equivalent current entrypoint, complete document inventory and content review. Graphify freshness inferred from allowlisted compare only, not independently rehashed; strict document reviews and N2/N3 independent acceptance remain incomplete.
- GOV-B04 OPEN: exact-head CI, branch protection and complete baseline/after metrics not verified; GitHub workflow-run lookup for historical main/head returned empty (not proof of absence or failure). Render connector requires a selected workspace; no changes requested. No production data or paid Gemini. Do not merge PR #13 or initiate deployment.

## 2026-12-01 pre-merge partial candidate (not accepted)

Base main ffd0a75546010a05bae5c1132fb1b465f19a1054; no open PR at initial inspection. New branch improve/shelter-premerge-20261201; expected PR #12 (verify actual number after creation). Desktop presentation candidate: dashboard three-column metrics and rounded progress, desktop-only removal of resource-estimate and AI regression panels, animal list controls moved to heading with responsive wrap, health category display order and text colors, pool two-line counters, day all-worker selector with skill-filter reset and week selection retained, workload wording and staff progress. No task priorities, backend, protected research corpus, calendar card geometry, production data, or deployment settings intentionally changed. Existing regression evaluation remains available on mobile and through backend/CI. Added isolated browser test for read-only controls; not yet executed. Existing manager calendar geometry, per-viewport acceptance, drag performance, notification workflow, implicit NLU and data discrepancy require further work. Local clone DNS failed; remote read/write connector works. Committed Graphify source 433265ac is 65 commits behind base; used old topic pages only as navigation and compared actual source. No fresh graph or visual baseline measured locally. Main baseline: 12 successful workflows, real Gemini skipped. Branch protection read returned 403. No paid calls. Do not merge, mark ready, or deploy. Pending new CI and document reviews; no PASS claim for candidate.

## Current amendment blockers (2026-11-30)

- AM-B01 PARTIAL: implemented verified vaccine/deworm omission and exact disputed-record void inside approval with rollback; 233 care regression tests passed on 6e75fe. Additional photo/date guard and 29/29 browser acceptance passed at d84310d. Conflicting clinical origins, unsupported/ambiguous combinations and later events without attributable baseline stay blocked; no global reconciliation certification.
- AM-B02 PARTIAL: public withdrawal disabled; owner-scoped offline name/date/result/reason/evidence/note collection and confirmed submission, 89 draft tests pass. Broader free-form NLU and independent held-out evaluation remain uncertified. Real Gemini explicitly optional for this task; no paid run.
- AM-B03 PARTIAL: draft document and fresh Graphify audit passed at d84310d; independent strict review and manual UX still pending.
- AM-B04 CLOSED for versioned CI: historical v2 unchanged/pinned; current 151 contracts and three 189-case offline acceptance modes remain separately enforced at 100%.
- AM-B05 CLOSED: cancellation preservation and rollback regression passed.


## Remaining N3 and research scope (2026-11-30)

- Automated workflow blockers CLOSED: N3 responsive UX 46402272705 and research validation 46402272803 completed success at d84310d; all 12 workflows green. No runtime changes needed.
- N3 manual scope OPEN: 586 axe incomplete node observations and 21 small-target diagnostics were traced to two controls; targeted correction passed at 017de22 (0 small targets); incomplete diagnostics require human judgment; physical devices, assistive technology and independent usability evidence not certified. N3 full gate stays IN_PROGRESS.
- Research scope OPEN: historical baselines are not current acceptance results; 10001-node legacy graph dry-run p95 5.418 s; no real Gemini requested, no independent held-out certification. NF not started.

## Amendment continuation blockers (2026-11-30, Draft PR #11)

- AM-B01 PARTIAL: result/note/date transactions and physical-fact safeguards implemented, full apply matrix (including annual and multi-level dependencies, independent no-add decisions and verified treatment changes) not independently validated.
- AM-B02 PARTIAL: public legacy withdrawal/preview/correction creation blocked, employee/manager UI and bounded chat integrated; private historical helpers remain, broad NLU and frozen replacement corpus not completed.
- AM-B03 OPEN: document/Graphify review gates failing; local clone DNS unavailable; no production migration or true Gemini paid run. Remote browser evidence available.
- AM-B04 OPEN: frozen 189-case workflow evaluation includes 40 old reversal contracts (16 successful withdrawals, 24 old preview guards). Preserve dataset and threshold; new independent acceptance required. No release approval.
- AM-B05 PENDING: exact-source clinical cancellation schema/rollback fix cb41bd8 CI.

## V9 post-main regression repair candidate (2026-11-30)

Base main: `3ab98aea5040ed7d1ee3fbc0943eafbe88ad0dec`. Real CI run 46335721748: 34 weekly tests, 2 failures (legacy vaccine link and related schedule), 19 workflow tests, 1 failure (manager-review guidance). Run 46335721758: 1 frozen evaluation test failure (six physical-care cases) and 3 draft-suite failures (idempotent identical requests, mixed-mode replay, registry inventory). Frontend builds and Graphify build succeeded; deploy skipped. Prior graph metadata 433265acb4ca6c6f56be6eef44127845f7214090 is stale for this base; direct source/CI log review used.

Candidate changes: prevent showcase seed from contaminating isolated weekly fixtures, keep clinical-void safety blockers; bind withdrawal receipt fingerprint to login, verify concurrent retries return the exact same receipt and one withdrawal only, reject other-login reuse; mixed modes compare live replay to both previews and still require only one winning transaction; keep explicit manager review guidance on blocked reports; verify all 11 registry names, role and model exposure. No production database, paid Gemini, Vercel settings or frozen research dataset modified.

Frozen v2.0 conflict (reversal-16/17, 26/27, 36/37): old corpus expects successful direct employee withdrawal of physical care reports; V9 requires manager evidence and protects actual care. Retain original dataset, expected results, fingerprint and 100% threshold, and report these as failures. Do not mark the frozen evaluation passed or deploy without matching required evidence. A separate predeclared policy acceptance version needs review; no lowering or bypass of research/deployment gates. This candidate is awaiting actual GitHub Actions results; no complete acceptance claim.

﻿# 阻礙

| ID | 狀態 | 已知事實與恢復條件 |
|---|---|---|
| B-01 | CLOSED | 使用者已提供第 2–7 階段、集中 CI 與最終驗收條文。 |
| B-02 | CLOSED | 已依新指令建立第二至第七階段的 Active Goal，繼承既有第一階段。 |
| B-03 | OPEN | GitHub Secret metadata 已確認名稱存在，未讀取內容或實測權限。25 個 GitHub Pilot 對帳為零；其他歷史用途及供應商計費未對帳。USD 5／3,000 次（含所有試驗及重試）限額和手動入口已實作。取得全歷史用量證據、核對當日定價及模型版本、正式保留整組額度後才能啟動。 |
| B-04 | OPEN | 未取得獨立測試者提供的盲測資料。取得後獨立凍結來源、指紋和排除項。 |
| B-05 | CLOSED | SHELTER_REMAINING_REQUIREMENTS.md §6 已恢復 18 款具名情境。通過狀態另見逐項矩陣。 |
| B-06 | OPEN | 37 款報告由完整剩餘規格 §9 恢復。更早完整 29 章逐字來源仍缺。 |
| B-07 | OPEN | 凍結 v2 只有 15 個工作項目家族，原始 189 個獨立家族未由此版取得。另版獨立樣本須先形成、審查與凍結才可採用，保留 v2 原樣。 |

## 新計畫阻礙（2026-11-29）
- N-B01 OPEN：Graphify source SHA 為 a6ec55a，main 945d5a3，六個 commit 含程式碼變更；新分支須成功重建並核對 metadata。未解除前不依過期索引改寫程式。
- N-B02 OPEN：目前執行容器 GitHub DNS 解析失敗，且無 gh CLI；已使用 GitHub connector 建立獨立分支。無法直接 clone、安裝 Graphify 或本機啟動完整測試。需以 GitHub Actions 實際產物解除。
- B-03 沿用：歷史 Gemini 累計用量未對帳，不啟用真實付費研究實驗，不重置台帳。

## 新計畫更新
- N-B01 CLOSED：N-E02 圖譜生成成功；N-E03 再更新 metadata。
- N-B02 PARTIAL：遠端 GitHub Actions 已完成六項既有驗收，無法直接 clone／本機瀏覽器限制仍存在。
- N-B03 OPEN：N2 實作尚不完整（非外部授權問題）。全功能 Registry、一般 temporal/slot/entity/DST fallback、300 新語意情境、聊天元件專用視覺驗收、完整 N2 指標仍待實作及測試；未達 N2 gate 不得進 N3。不以六項 CI success 取代新要求。
- B-03 仍 OPEN：歷史 Gemini 用量未對帳；真實付費 job skipped，未知成本/Token 不填零。

## 2026-11-29 接續更新
- N-B03 PARTIAL：N2 的比較照護及唯讀時間 fallback、300候選、180開發集 HTTP 已有實際證據；新開發集 intent accuracy 129/235、Macro-F1 .5970、case exact 71/180。需繼續完整解析／Registry／entity／context／slot／時間驗收、review/freeze及 validation/held_out、聊天外觀比較，不得用 CI success 或未測指標代替。B-03 付費研究仍 OPEN。
- N-B04 OPEN：本次 connector 無完整逐任務讀取與模型 Token 遙測；record CLI 已提供 caller-reported ledger，僅保存可核對範圍及未知 null；尚無同一任務前後的 Token／tool-call／耗時配對比較，不宣稱節省比例。

- D-B01 OPEN: initial document synchronization scope incomplete; see stages/DOCUMENT_SYNC.md. Container GitHub DNS unavailable; run new CI remotely. Existing UNKNOWN groups require explicit review before final acceptance.

- D-B02 OPEN: four managed groups remain UNKNOWN, graph impact traversal truncated, unmapped sources and broader API/semantic lifecycle checks remain; strict final gate not passed. See current CHECKPOINT and D-E03.

- D-B03 OPEN: full documentation coverage, runtime OpenAPI/semantic consistency, actual content reviews, paired work metrics and safe cleanup not completed; latest 12/12 draft gate does not certify them. N2 business changes not attempted in this increment; offline baseline unchanged. B-03 still blocks real Gemini. Container clone DNS unavailable; remote CI succeeded.

- D-B04: full review still pending; new runtime contracts cover a declared subset. Do not certify full document sync or N2 from draft workflow success.

- N-B05: complete broad semantic fallback, multi-intent, all business functions, dataset quality review/freeze and remaining metrics still required. New incremental regression evidence pending. B-03 real Gemini remains blocked.


- D-B04 PARTIAL: fresh audit normal errors=[] and 16 tests, strict still exit 1 on managed document/impact coverage review. Three unmapped changed source files listed in D-E07; no certification of remaining groups. 
- N-B05 PARTIAL: N-E07 eight high-level registry entries/slot handling and 180 dev results; implicit 5/25, overall intent 139/235. General semantic function routing, multi-intent, full annotations/metrics, review/freeze and validation/held-out, chatbot-specific visual gate still incomplete. B-03 paid Gemini remains blocked; N3/NF not started.

- N3-B01 OPEN: new six-width baseline/candidate and real browser acceptance results must be collected and evaluated; broad per-page visual/geometry/contrast/keyboard/usability/performance acceptance incomplete. N2 and strict document gates remain unverified, no merge/deploy. Exact full retrieval workload unavailable.

- N3-E01 verification completed: all 10 GitHub Actions workflows succeeded at 1b580ba345450a3739a67883a9d61890ff74955a. Browser acceptance 46254283219, job 141319266820: both new N3 interaction tests passed; 23 total tests, 38.232s, OK; artifact 15307920072. Responsive UX 46254283195, job 141319266641: 48 baseline and 48 candidate captures, widths 360/390/768/1024/1280/1440, document_overflow=0 and main_overflow=0 for both; artifact 15307586655. Research validation 46254283203 success. N3-01 verified for the scoped interaction and viewport tests; broad per-page review, visual differences, WCAG AA, performance, and complete N3 acceptance remain incomplete. N2 IN_PROGRESS, NF NOT_STARTED. No main merge or deployment.

- N3-B02: N3-E02 paired viewport run requires final log/artifact inspection; complete accessibility audit, remaining per-page UX, operation-cost and performance tests pending. N2 and final document gates remain unverified.

- N3-B02 update: paired run passed; no further run pending for N3-02. Remaining 2434 small-target observations require deduplication, exception analysis and actual interaction checks; no full WCAG or user study certification. N2 and strict document gates still open.


- N3-B03 PARTIAL: N3-E03 final CI succeeded, actual Stage2 loaded-state defect in test environment resolved; 98-pair automated and visual scope verified. Manual criterion review (586 incomplete observations), physical devices/assistive technology and representative-user evidence unavailable in connector/CI environment; full N3 acceptance not claimed. Existing npm audit findings require separate deployment review. N2/strict document gates remain open.

- DEPLOY-B01: gate implementation and remote dry-run evidence verified; actual Vercel production deployment is fail-closed until owner sets credentials and VERCEL_DEPLOY_ENABLED=true. Previously reported 24h rate-limit status still requires reconciliation; no live deployment API call. Existing research/strict document gates unchanged.

## V9 recovery follow-up (2026-11-30)

Verified remote source `cdbb1d8701e86d0e1f258973e1dac99315f78a9d`: weekly 33/34, care dialogue 13/13, chat workflows 19/19, followups 12/12, draft regression 86/86, browser 26/27, frontend builds success. CI runs 46337627758, 46337627766, 46337627868. Frozen direct-withdrawal cases 16/17, 26/27, 36/37 failed in all three modes; historical comparison unchanged. Graph benchmark 100/1000/10000 and document audit failed. The earlier five of seven regression methods are fixed. No deployment success evidence.

Candidate: restore completion-vs-correction distinction for nonphysical observations using explicit retained-observation journal events; preserve current-stay unstarted undated independent vaccine checks; benchmark fixture registers actual synthetic report identities; new `v9-manager-verified-synthetic-misreport` execution policy adds unauthorized-direct-withdrawal rejection, employee correction request, manager evidence review and exact clinical void when needed, then approval. Original 189 rows, split, final assertions and 100% thresholds unchanged; original execution path remains selectable via `--reversal-policy v2-direct-withdrawal`, and paid experiments retain original policy. Paired analysis rejects mixed execution policy. This is new product acceptance execution, not a new measured result of frozen research v2.0. No paid API or production DB. N2/N3 independent acceptance and strict review remain incomplete.

## V9 second-round remote evidence (2026-11-30)

Source 684580d508b27da8efc5408d7f6baf86d24116e3: all 34 weekly schedule tests, 13 care dialogue, 19 chat workflows, 12 followups passed (46339176177); Chat Agent backend and frontend jobs succeeded (46339176257), draft suite 86/86. Browser 27/27 passed (46339176158); new-policy offline three modes 189/189 each (46339176338); semantic pilot and mock all succeeded (46339176193); normal document audit success (46339176372); natural-language development baseline success (46339176233). Vercel gate plan tests success, actual deploy skipped (46339176181). Graphify and N3 UX did not trigger on this branch; new candidate fixes those missing evidence triggers and adds formal recovery/property tests. No thresholds removed. Current source research validation still running at observation. Original frozen v2 direct execution failures remain historical evidence; revised execution not comparable. No production DB, paid Gemini or deployment. Strict final N2/N3 remains not accepted.


## Amendment intake remote evidence (2026-11-30)

Tested source `e87c648a44b6414830d62dcbf66e38763bfc5598`; Draft PR #11. Reversible care workflow regression run 46382630102, backend job 141725126737, completed success: 37 weekly, 15 report history, 27 care recovery, 98 recovery, 13 care dialogue, 19 chat workflows, 12 followups (221 total, no failures/skips reported). Dynamic allowed-pair matrix and stale-form/second-request HTTP tests passed. This does not verify result/date apply, withdrawal shutdown, UI or full amendment E2E. Document consistency run 46382630107 failed with `critical document requires review: care` (artifact 15359845607); Graphify run 46382630100 built fresh index for exact source (175 files) but failed its document audit (artifact 15358459429); extraction warning HealthPage.tsx. No review receipt or gate altered to hide failure. Other workflow snapshot: Vercel read-only gate 46382630060 success; natural-language baseline 46382630118 success; hybrid scenario 46382630046 success; semantic pilot 46382630193 success; chat agent 46382630076 success; responsive UX 46382630016, isolated browser 46382630127 and research validation 46382630176 still in progress at observation. Main verified unchanged `663729fb69285f60f704f7e53988d0aafc2991fd`; no merge/deploy requested. Local clone DNS failure; no screenshots of unimplemented UI. Pure evidence commit is not a new tested source.


## Amendment UI candidate (Draft PR #11)

Employee completed report cards now open the existing report dialog in amendment mode, with server-supplied options, current result/note, observed version, reason, optional date and evidence reference. Existing photos are displayed, not uploaded through this candidate. Manager resource page lists requests and permits preview/reject and explicit per-task retain confirmation for the supported note-only apply. Direct withdrawal buttons removed from these two pages; legacy API, Chatbot and clinical correction flows remain outstanding. Browser tests replace obsolete direct-withdrawal UI assertions with amendment cancel, approval and stale preview/reject assertions; existing backend legacy tests retained. No result/date approval, full dependency choices or full acceptance claimed. No changes to production deployment settings. Previous source completed 9/11 workflows; document and Graphify document audits failed. New exact SHA CI required.


## Result/clinical-date transaction candidate (PR #11)

Version-bound result application, effective observation overrides, explicit scoped task cancellation/retention and mandatory new target addition/reuse, with clinical-date delegation to the existing audited verified-fact service. Physical outcome changes with unresolved facts remain blocked; no procedure performed or records invented. Task cancellation retains rows and releases placements; old dependency edges archived in report events. Manager UI exposes allowed decisions. Tests add health result cancellation and re-add without reviving cancelled tasks; previous intake nonmutation assertions preserved. Exact source CI pending. Legacy withdrawal and Chatbot retirement still outstanding. No claim of full acceptance.


## Versioned evaluation separation candidate (2026-11-30)

Source ab8693cef48b492d3d1f446c048e56dae83bda18: current operational contract is independently required at 100% and all safety assertions in offline and mock modes. The legacy v2 workflow/paired metrics and isolated evaluation test are replayed unchanged against fixed V9 source 684580d508b27da8efc5408d7f6baf86d24116e3, rather than expecting retired withdrawal behavior on the new service. Historic failures on the new source remain evidence. AI evaluation page executes the current isolated operational 189 cases, labels its policy and source digests, and uses a new cache key; semantic metrics remain explicitly scoped to the 149 annotated unchanged cases. No thresholds, original corpus, Vercel settings or real Gemini modified. New CI evidence pending; no release approval.


## Verified omission correction candidate

A failed vaccine/deworm report can be amended to successful only after a manager verifies occurrence, the employee provides a clinical date within the original stay/report interval and evidence, and the service proves no conflicting same-stay records or clinical reports. Preview is read-only; the approval writes a new exact clinical row and immutable origin/amendment event in the same savepoint as the effective report and task decisions. Existing rows are not adopted or overwritten. This uses the existing clinical amendment ledger with null before-image; clinical date and void readers include that exact origin. New HTTP rollback, duplicate and missing-evidence tests require remote verification. No unverified physical outcomes enabled. Gemini not required for this scope.


## Atomic disputed record reversal candidate

A manager may mark the underlying medical fact disputed without changing formal data. When an exact void preview has no clinical/dependency blockers and the employee supplied evidence, the report amendment preview includes the proposed void; the same approval savepoint archives the erroneous record, applies every explicit cancel/retain decision, creates/reuses required retry work, updates the effective version and preserves the original completed task. While an amendment is open, the independent void API cannot bypass this review. Added vaccine cancel and deworm retain rollback tests. Unknown/shared/started clinical provenance remains blocked. Fixed the new localized status filter so `我的` is not treated as an animal name; the prior CI failed the 40 new flows on that lookup, not on business transactions. New source CI required.


## N3 measured residual target correction

Downloaded exact d84310d N3 artifact; all 21 small-target observations reduce to two controls: quota link on dashboard/dashboard-chat and skill checkbox on resources across seven widths. Scoped CSS sets minimum 24 CSS px dimensions; new comparison checks all 21 candidate instances without changing historical baseline or other assertions. Candidate exact-source CI required; no broader UI/backend changes. npm ci reported 8 vulnerabilities (5 moderate, 1 high, 2 critical); advisories not identified in log, no unrelated dependency upgrade. Physical device, assistive technology, independent user testing and strict final review remain pending. No main merge/deploy.


## N3 residual targets and exact-source automated acceptance (2026-11-30)

Tested source `017de22e3d044cb3b7b6884c11522271ab6852e1`: all 12 workflows completed successfully. [Responsive UX 46404427251](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46404427251), job 141798947858, [artifact 15371478970](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46404427251/artifacts/15371478970): 98 unmasked paired captures (14 states × seven widths); before/after overflow 2/0, small target observations 2679/0, axe violations 333/0, page errors 0/0; 25 geometry exact, 0 pixel exact (intentional N3 changes); incomplete axe observations 563/586, navigation medians 795.225/797.3 ms. Find-animal and first-use-guide each 12/12 before and after, medians 4/3 actions; elapsed 342.63/345.165 and 159.045/148.92 ms. Both specific 24px target families passed all seven widths. Prior aea0ccb runtime run 46404256766 also passed; checkpoint enum fix 017de22 changed documentation only and exact source now passed document/Graphify. [Research 46404427517](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46404427517) success; no real Gemini. Main unchanged, Draft PR #11, no production deploy. Full manual/physical-device/assistive-technology testing, 586 incomplete observations and strict independent acceptance remain open; do not claim WCAG certification. Dependency audit warnings noted earlier remain untriaged.

- Document consistency: [46404427539](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46404427539) — success
- Vercel deployment gate: [46404427133](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46404427133) — success
- Graphify code index: [46404427143](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46404427143) — success
- Chatbot natural-language development baseline: [46404427184](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46404427184) — success
- Reversible care workflow regression: [46404427027](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46404427027) — success
- Chat agent regression: [46404427471](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46404427471) — success
- Hybrid workflow scenario acceptance: [46404427203](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46404427203) — success
- Amendment operational acceptance: [46404427216](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46404427216) — success
- Chatbot semantic router pilot: [46404427063](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46404427063) — success
- Chatbot isolated browser acceptance: [46404427130](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46404427130) — success
- Chatbot research validation: [46404427517](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46404427517) — success
- N3 responsive UX: [46404427251](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46404427251) — success

## 2026-12-01 PR #12 first runtime candidate CI snapshot

Runtime SHA `66ef8b668d6b1aca810f6680ca06251092d5e70b`. Nine PR workflows passed: chat agent 46461576786, amendment operational 46461576438, natural-language baseline 46461576692, deployment gate 46461576740, semantic router 46461576499, care regression 46461578365, hybrid scenarios 46461576633, isolated browser 46461577319, research 46461576465. N3 responsive 46461576938 still running at observation. Document consistency 46461576595 and Graphify 46461577176 / 46461530665 failed on three stale source-bound document receipts (semantic, n3, amendment). Fresh graph extraction reported 180 files and fingerprint 0e1c9ccb973a0c573a1707a65651699afda03ded5352fac9bf407fbce6d2f5da; publication not established. Reviewed affected document scopes and updated pending receipts with exact hashes from actual audit logs. No independent approval, gate changes, or test weakening. This evidence-only follow-up requires its own checks; first runtime success does not certify a later head. PR remains draft and not ready; production discrepancy and remaining requested functionality unimplemented; no production deployment or merge.

## PR #12 second candidate (pending verification)
- Reuse task-style amendment cards for manager and employee, retain cancellation history and task colour; hide legacy correction panel only at desktop widths. Preserve backend and mobile legacy review path.
- Personal week uses a larger quarter-hour scale and lane-aware minimum column width, no per-card scrollbar; manager scale/width unchanged in source. Visual acceptance and long-name overflow not certified. Desktop personal day action row stays horizontal. Resource shift lookup indexed once per task snapshot; no benchmark claim. Existing placement API retained. Added staff setting/shift headings and guide cards/branch diagrams using existing descriptions (not yet generated from server registry).
- Bounded injury observation family, explicit role guidance and owner-scoped suggestion only; no new write path. Added isolated HTTP regression. No real Gemini, full general implicit NLU, production reconciliation, notification redesign, optional-note contract or measured drag acceptance yet. All 12 prior-head CI workflows passed; new exact-head CI required.

## PR #12 notifications and optional notes candidate (pending verification)
- Added request-derived station notifications, separate idempotent user read receipt, role scope and centralized 24h/30m thresholds. Login/polling only; existing reversal outbox remains responsible for affected assignment cancellation. Added HTTP scope/read/approval tests. Normalized absent/null/blank notes for modern/legacy report forms, draft and new-task schemas; amendment null preserves previous note and blank clears. Explicit report no longer requires skip-note turn; updated previous expectation to assert first-turn draft and no write. Required result, date, amendment reason and confirmation remain. No production data writes. Exact-head CI pending.

## PR #12 subsequent candidates (2026-12-01)

- Second candidate `63a41f055a83b42c334d6eebf29f6d4d50f4b943`: 10 of 12 workflows passed; document and Graphify receipts stale. Responsive UX 46464421060, isolated browser 46464421423, Chat agent 46464421184, care 46464421145 passed. Third `054980c43af7e1475638bdc997a1880f17ca92aa`: CI exposed employee notification read RBAC (403) and old compulsory-note expectation. `ed6e32036567436cb03543911a5c771128b7878e` fixed precise read authorization and note draft replacement; live care test 46466484196 then failed on normalized comma assertion. New candidate retains substantive assertions with canonical punctuation. Historical replay logs are not current-source failures.
- `314dd8b2bb917cd0142e19853a2e5f804a0f72e5` added drag hover/ghost/edge scrolling, personal lane width and read-only diagnostic. Added focused browser and diagnostic tests plus source mappings in follow-up. Exact-head CI is required; no all-green claim. Render service metadata identifies main and no accessible Postgres; production SQLite findings remain uninspected. No main change, production deployment or paid model. Strict N2/N3 independent review and actual drag before/after measurement remain pending.

## PR #12 paired drag evidence and performance repair

Exact source `4c6bc480620c2e86f183166dd7f958e2b4382e94`, base `ffd0a75546010a05bae5c1132fb1b465f19a1054`: [schedule-drag-paired job 142021379662](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46467863209/job/142021379662) succeeded; [raw artifact 15402915776](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46467863209/artifacts/15402915776). Three measured trials, 180 events each; main/candidate frame interval proxy median 33.9/36.7ms, p95 38/39.1ms; handler median 0.2/0.7ms, p95 0.3/0.9ms; long tasks 1/0; LayoutCount 60/121 and RecalcStyleCount 60/121, script duration 1.840623/1.796973s; zero placement writes and identical 16 allowed/13 blocked targets. Both resting manager card dimensions 144×64px and 12px font. This is a regression in several metrics, not proof of improvement. Follow-up removes redundant per-hover parent state updates (the live preview remains), reads scroll bounds in capture before DOM writes and avoids clearing live text between valid target cells. Same benchmark must be rerun. No real mouse/production measurement or independent acceptance claimed.

## PR #12 rule-derived guide and remaining operational acceptance (2026-12-01)

The four care graphs are generated from backend RULES/GROUPS/next_task, with explicit annual vaccine, sterilization provenance and readmission edges; task color authority is shared with the schedule. A read-only authenticated guide route exposes public workflow and role/confirmation metadata from the registry. Chat suggestions and common prompt examples only populate the composer; explicit send and existing server confirmation remain required. Injury observations support scoped explicit pronoun references and additional injury vocabulary; candidate task selection is limited to today's owned legal tasks. Affected-assignment notifications reuse the existing outbox and shared query in the bell; no new write authority or offline push. Added HTTP rule graph, 24h/30m boundary, rejection and browser prompt-fill regression tests. Exact-head CI pending. No real production SQLite access, paid model invocation, independent manual acceptance or deployment.

## PR #12 exact-head verification and consistency diagnostics

Graphify still builds and audits on CI; the publisher now keeps an intact committed index when the indexed source fingerprint is unchanged. The generated-only commit message no longer requests skip CI. A separate non-source verification manifest can trigger all existing PR workflows on the final tree without a bot-generated moving HEAD. No acceptance criteria are relaxed. Added publication guard regression on evidence-only commit, corrupted graph and modified source. Read-only diagnostic --include-evidence now compares live and cached findings, emits limited source records without notes/photos, and fingerprints the evidence. It never repairs production or makes medical conclusions. Resource pool counts follow the same search and skill predicates as the list; daily totals derive from backend capacity/availability and assigned tasks. Latest source CI pending.

## PR #16 independent development checks, 2026-12-03

PR #16: the API confirms the two original artifacts are present and unexpired. Download redirects to the Actions blob host returned HTTP 403 in this environment. Rebuilt the same source fingerprint locally for diagnosis. Six critical document groups need an authorized maintainer. Independent annotated families, actual duration data, daily/weekly priority policy, research budget ledger and PR-specific release approval remain external requirements. No receipt status changed.


## 2026-12-03 — T03 external side-effect boundary (source inspection)

`weekly_schedule.report_in_transaction` calls `care_photos.save` before the SQL transaction commits; `care_photos.save` writes a new local/S3 object and returns its key. Existing SQL-only preview correctly excludes photos. SQL rollback alone does not remove an uploaded object if a later SQL write fails. Source-backed gap, not a measured production failure. Design/test compensating only newly created objects with exact ownership and explicit commit/rollback outcome; do not delete existing clinical photos, do not assume remote storage access or ambiguous commit outcome, and do not claim zero external side effects before isolated tests. No production storage touched. SQL-only fault tests can continue independently.


## 2026-12-03 — Photo storage compensation scope

Local compensation candidate is limited to known active transaction rollback and exclusive new files with unchanged identity; existing files, replaced files, unknown/ended transaction and remote objects are not removed. S3-compatible conditional create/version-specific compensation capability, outer commit failure, crash recovery and durable reconciliation still need proof. No provider operations, credentials or production object deletion. Do not claim cross-resource atomicity from local tests.


- T03: synchronous local compensation does not prove hard-process-crash recovery. New isolated subprocess candidate measures reference/object state without deleting anything; authorized remote manifest, ownership/version and reconciliation evidence remain missing. No cleanup authorization.


## 2026-12-03 — T04/T03 follow-up

- Exact 02375369c055bbffcd244efae5c6441b8f68a805 Care 47076043191/backend 144147421879 success: 101 weekly tests in 37.401s; CORE_LOCAL_PHOTO_CRASH_DEV phases=3 unreferenced_after_precommit_exit=1 committed_reference_preserved=1 integrity_ok=3 cleanup_attempts=0. T03 local crash child PASS; remote reconciliation remains PARTIAL. Latest observed 9 success/2 failure/1 in progress (N3); exact main unchanged. T04 candidate remains unverified; six document reviews, Graphify publication, independent evaluation and other external prerequisites remain blocked. Conditional authorization only after all requirements pass.


## 2026-12-03 — T09/T04 follow-up

- Exact d08dcfb3560929e16a5e1cd7071cc4c414d71096 Care 47077269613/backend 144151663833 success: 102 weekly tests in 49.745s, 300 aggregate executions; CORE_REPORT_REASSIGN_STAY_DEV rejected=5 read_only_previews=3 idempotent_replays=1 committed_reports=2 stay_transitions=1. T04 reassignment/stay child PASS, full parent PARTIAL. Exact observed 6 success/2 failure/4 in progress; Document 47077269806 actual log still six required reviews. T09 candidate pending; formal repeated representative paired workload, genuine timeout attribution and policy approval remain open. Other parent and external acceptance gates unchanged.


## 2026-12-03 — T12/T09 continuation

- Exact 422fb8ea579df5b93205cbbac1503a72b123d24c: 12 workflows terminated, 10 success/2 failure (document 47077730445, Graphify 47077730421). Care 47077730428/backend 144153250699 success, 103 weekly in 35.442s, 301 aggregate executions. CORE_REAL_SOLVER_BUDGET_PAIRS_DEV six real previews, two FEASIBLE with actual UNKNOWN rest phase at 0.1s, four OPTIMAL at 0.5/1s; 4 urgent assigned each, 24 fixture reserved quarters including fixed, no overlap; solver ms 103.11/103.10/180.83/225.71/171.44/226.40. T09 child PASS, parent PARTIAL; not representative or timeout attribution. T12 candidate pending. No historical shift date inference or date-filtered solver claim; wider date-scoped language, independently evaluated families and external reviews remain outstanding.


## 2026-12-03 — T13 continuation

- T13 candidate: supplement found knowledge receipts with observed SHA256 bytes of actually cited allowlisted runtime source files (care_workflow.py/chat_workflows.py), keep original passage hash and role filtering; missing/packaged file null, unknown paths ignored, denied/unknown receipt unchanged. Four real HTTP cases, alias equivalence, absent source, denial/unknown and untrusted path tests; full isolated SQL snapshot and zero model calls. File hash is not Git SHA, proof of loaded code or independent approved historical SOP. No additional corpus or write permissions. Graphify stale bde1b382..38dea45 ahead 94; function-registry/workflow-graph leads, actual chat_extensions, chat_workflows, care_workflow, telemetry, tests and guide inspected; cumulative retrieval metrics null. Exact CI pending. Approved additional external SOPs, independent citation/role/relevance gold and historical source evidence remain outstanding. T13 full parent PARTIAL.


## 2026-12-03 — T10/T12/T13 continuation

- Exact 38dea45a043c130b7f955f50b7619472db9641c3 Care 47079267319/backend 144158567296 success: 104 weekly in 49.238s, 302 aggregate executions. CORE_SHIFT_DATE_PROVENANCE_DEV legacy_unknown=1 inside=2 outside=1 missing=1 migration_repeats=2 rollback=1 model_calls=0. T12 date child PASS; one old browser run cancelled after newer source, other gates not all accepted. Exact d75451a400d50550da277781f5db3507ae383335 Chat 47079587350/backend 144159689136 success: 119 drafts in 7.284s, CORE_KNOWLEDGE_SOURCE_VERSION_DEV known_cases=4 alias_stable=1 unavailable=1 denied_or_unknown=2 untrusted_path_ignored=1 model_calls=0; real Gemini skipped. T13 source child PASS; external SOP and independent acceptance absent. Current d75451a last observation 5 success/2 failure/5 in progress. T10 candidate: two actual HTTP local/global paired synthetic workloads with precisely 32 or 33 occupied movable boundary tasks across four/five daily shifts, one unassigned urgent task with genuine post-baseline event, separate movable veterinarian task, fixed task and out-of-window task. Both cases must fall back when full on-time coverage is impossible; 32 allows one bounded expansion; 33 exceeds cap. Check SQL preview snapshot, committed occupancy, fixed/outside rows, stale alternate apply; log actual vector/status/latency/movement without requiring timing-independent optimum equivalence or claiming a speedup. No runtime, policy or frozen changes. Graphify stale bde1b382..d75451a ahead 95; workflow-graph/transaction-safety leads and actual weekly_schedule solver/local expansion/task/shift/test code inspected; retrieval totals null. Exact CI pending. Formal larger representative paired workloads, cross-disruption statistics and independent evaluation still outstanding; twelve parents PARTIAL and T01/T14 BLOCKED.


## 2026-12-03 — remote photo boundary follow-up

- T03 candidate: actual report/amendment HTTP and SQLite rollback paths with isolated in-memory synthetic versioned object provider; pre-put rejection, persisted put/lost acknowledgement, actual post-put SQL failure on each writer, committed references, duplicate replays and unrelated-object preservation. All unreferenced keys are unresolved, not authorized deletions. Actual provider version persistence, ownership and authorized offline reconciliation manifest still missing. No real network/store/DB, no runtime change or cleanup. Graphify stale bde1b382..bbf6f66 ahead 96; transaction-safety leads and actual care_photos/weekly_schedule/report_amendment/test code inspected; retrieval totals null. Exact CI pending. No inference from synthetic provider versions to actual storage ownership or reconciliation eligibility; no delete authority.


## 2026-12-03 — T08 continuation

- T08 candidate: recognize actual rule (animal:catalog label optionally @date), readmit, health-event, UUID, recursively wrapped carry/followup and UUID collision suffix IDs in report subject only. Compare entire recognized ID set to today's authenticated own candidates, not global lookup; maintain same generic rejection and existing exact imported-ID matching. Add 13 denied known/unknown imported ID shapes, owned legacy and note/date distinction tests. No new writer, no model or production data. Graphify stale bde1b382..c78a9ec ahead 98, 34 source paths; dialogue-state/semantic-parser leads and actual main.build_tasks, weekly_schedule.populate, report_reversal.child_id, chat_agent, chat_intent, fixtures inspected. Cumulative line/token/elapsed null. Exact CI pending. Independent semantic families, clarification quality and other entrypoints remain open. Six formal review receipts still required.


## 2026-12-03 — T05 continuation

- T05 candidate: current graph report projection now requires the current task state done, consistent with current_edges and clinical correction scope. A contradictory imported pending task with active historical report is counted unknown, not a projected report/version/clinical edge. Real HTTP vaccination-record submission/manager verification plus independent literal node/edge identities, attestation vs verified flag, contradictory state, identical-value delete/reinsert (disposable test only) and traversal/RBAC/read-only snapshots. Reuse clinical origin sequence authority; no new business writer, no production deletion. Graphify stale bde1b382..074c772 ahead 100; workflow-graph/transaction-safety leads, actual graph, journal, clinical_record_correction, care_recovery, report_history and tests inspected; cumulative metrics null. Exact CI pending. Independent larger gold across graph families, provenance/unknown coverage, other domain edges and policy approval remain outstanding.


## 2026-12-03 — T02/T06/T07 continuation

- T02/T07 candidate: preserve existing admin apply_action validation behavior and add four stable rule headers (field set, field value, deworm date scope, future vaccine date); trace allowlist scoped by actual function/status, no arbitrary rule or unauthorized correlation. Real HTTP preview/confirm using five deliberately invalid disposable stored candidate cases, full business snapshot unchanged, masked unauthorized/rejected receipts and correlated cancellation. T06 candidate: two real signed-read concurrent barriers (read-only plan and final correction), independently commit session expiry without version change, reject late publication/replay and create zero drafts. No new business rules, writers, data, policies, model calls or frozen edits. Graphify stale bde1b382..d318af5 ahead 101; function-registry/dialogue-state/transaction-safety leads; actual chat_agent, chat_telemetry, chat_intent and draft test sources inspected; cumulative metrics null. Exact CI pending. Broader cross-writer rule registry, all plan families, independent gold/latency distribution and official review remain outstanding.


- T12: T12 candidate: opt-in explicit 班表日期 condition for leave/shift only, distinct from rolling start, exact known ISO date within selected seven days, require all event kinds after selected baseline for that date; null legacy and other days cannot satisfy. Reject urgent/date combination and unsupported modifiers. Preserve original unqualified event presence semantics, same solver all current constraints, no model or auto-apply. Date-specific publication rechecks captured revision or exact resource population revision; apply uses existing revision/baseline/session checks. Real HTTP test missing baseline, role, invalid grammar, date-equivalence, other-day/null rejection, precise counts, read-only business snapshot, stale apply and consumed baseline. Graphify stale bde1b382..b1eef23 ahead 103; function-registry/workflow-graph leads, actual chat_extensions, weekly_schedule, chat_agent, chat_intent, tests; retrieval totals null. Exact CI pending. Wider language families, employee/event identity restrictions and independent evaluation remain open; six formal reviews still blocked.


- T04 candidate: four seeded actual HTTP report-vs-reassignment races, independent finite endpoint-pair oracle; injected last-event SQL failure with full DB dump equality; verified receipt ownership/retry/idempotency, one active report/event and child state. Nondeterministic winner, no claim both winners occurred. No runtime, schema, policy, frozen data or CI changes. Graphify stale bde1b382..1c4413d ahead 104, transaction-safety index and actual weekly_schedule placement/report writers and tests verified. Retrieval totals null. Exact CI pending. External review restriction remains; no receipt writes or bypass. Larger independent sequence/negative workload and reducer remain outstanding.


## 2026-12-03 — Substantive review findings

- Scoped substantive review at exact 59c82f3; read six managed docs, compare actual registry, selectors, date grammar, telemetry, care graph/writers, photo and duration authority, UI handoff, amendment submit/preview/apply, document_sync evaluate/final_errors, workflows and exact CI logs. Correct historical event date/final-commit wording and clarify amendment preview metadata write. Add current metrics and limits to six managed docs. Actual fresh audit unmapped care_photos and duration diagnostic; map only additive real dependencies to care/amendment and existing tests. No receipts, gates, workflows, business code, protected corpus, data or independent certification changed. Stale committed Graphify bde1b382..59c82f3 ahead 105; function-registry and transaction-safety leads only, exact sources checked. Cumulative retrieval counts/time/tokens null. New candidate CI pending; actual formal review/coverage/protected reviews and research remain open. The fresh 59c82f3 registry has unreviewed protected changes weekly_schema.py and stages/07_EXPERIMENT.md, coverage_reviewed false, eight managed groups pending (research/deployment acknowledged but not reviewed), six ordinary critical failures; correction requires new matching hashes and authorized formal review. No claim of full review or N2/N3 acceptance. Independent NLU, accessibility, actual labor data and clinical policy evidence remain open.

## 2026-12-03 — PR16 operational release conditions

Graphify publication resolved at 8364680; actual device and assistive-technology speech evidence unavailable in connector environment, and exact final CI required. Do not treat AX tree or synthetic touch as real-device acceptance. Scope conditional on owner evidence; PR16 remains draft. N2 deferred, strict research gate unchanged.


### P17 addendum CI observation — 2026-12-03
Tested source: `8d5886d1e8c598a4dc9c4f4659648f3f44b7ad73` (not the subsequent repair).
- 12 workflows finished: 9 passed, 3 failed (browser, document consistency, Graphify).
- Care: [run 47141938109](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47141938109), job 144379518981; 113/113 weekly tests passed, 52.285s; new-staff, skill scope and shift capacity impact markers passed, including no solver calls for preview, unchanged assignments, stale/duplicate rejection and preservation of completed work.
- Browser: [run 47141938313](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47141938313), job 144379738550; 37/38, 273.763s. Chat handoff passed. Resource-impact case failed at the final broad employee-name absence locator (11 matches remained). The reminder also renders legitimate candidate and capacity rows. This failure alone does not prove the target conflict remained or was cleared. Repair uses an exact affected-task ID row, checks its presence and reason before restoration and disappearance after restoration, and adds API verification of the same task ID; existing assignment, restored skill and zero solver/chat/apply assertions remain. New-head rerun required; no pass claimed.
- Responsive: [run 47141938122](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47141938122), job 144379519967; 98 pairs, zero overflow/small-target/axe violations/page errors; 585 axe incomplete checks, all located. Drag job 144379519621 passed. Physical device, screen-reader use and all new interactive states at every width are not independently verified.
- [Graphify run 47141938199](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47141938199): graph rebuilt, 178 files/3175 nodes/7535 edges, 32/32 and 7/10 retrieval checks, no regressions, artifact 15742929617. Workflow failed on semantic/care/n3/amendment review receipts; publish skipped. [Document run 47141938968](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47141938968) failed on the same receipts. No receipt fabrication, gate bypass, merge, deploy, or production changes. Branch remains outside the existing improve/** publisher scope. New-head evidence pending.

### P17-DG — BLOCKED_EXTERNAL_APPROVAL
PR #17 ca3193e9 had no submitted GitHub reviews. The accessible base had no CODEOWNERS or independently approved scope-to-reviewer mapping. Classic main protection was inaccessible (403); branch rules and available rulesets returned empty lists. An authorized maintainer must verify applicable required reviews/checks and source ownership, review the document and policy changes against their exact scope, and resolve coverage/protected-file findings. Preserve all existing receipts. Graphify development artifacts can be rebuilt without publication. Repository publishing scope and research/independent accessibility evidence remain open. Production authorization depends on original P17 and DG acceptance.


### P17-DG continuation — exact 61654a6 audit and dependency repair

- Exact source `61654a6cc3e96970651074289d018db8f0f347f1`: 12/12 PR workflows completed, 10 success / 2 failure. [Document run 47158673063/job 144439687431](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47158673063/job/144439687431) ran 31 lifecycle tests successfully; audit failed seven critical reviews (semantic, care, retrieval, research, sync, n3, amendment), coverage_reviewed=false, invalid_references=[], unmapped_changed_source=[.github/workflows/chatbot-isolated-browser.yml]. [Graphify run 47158672552/job 144439689647](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47158672552/job/144439689647) built and validated the isolated graph and fixed retrieval comparison; document audit failed, publish skipped. PR17 submitted reviews=[] at inspection. This is not full acceptance.
- Candidate dependency repair: map the exact browser workflow to semantic and n3 because it runs the already-mapped `tests/test_chatbot_browser_acceptance.py` and frontend build/unit suite with isolated fixture and disabled LLM; only PR trigger filtering changed in 61654a6. No workflow edit, runtime change, receipt write, gate weakening, research or production operation. Preserve protected registry and require independent approval of the proposed mapping. New exact-head CI pending; do not claim unmapped source resolved by CI until checked.
- Graphify-first: committed index source bb45bd1 compared to 61654a6, 23 commits / 235 changed paths, stale for current source; browser-acceptance topic used as navigation only. Inspected actual workflow, registry, document_sync mapping, governance spec, AGENTS, master plan and current checkpoint. Retrieval token/time/line totals null. External review, coverage/protected-file review, Graphify publisher scope and complete P17/DG acceptance remain blocked or unverified. No merge or deployment.


### P17-DG solo Owner migration — shadow signature primitive

Observed exact candidate 5ccbf4b228d25efbaaab90b178da23f4c5241a57: 9/12 workflows success, Document consistency 47160588984 and Graphify 47160589267 failed, N3 47160588929 in progress at observation. Reviewer handoff reports 31 lifecycle tests passed, seven ordinary review errors, 181 fresh graph files, 32/32 static and 7/10 related, no invalid references or unmapped sources. Fresh artifacts 15752838121 and 15753172731. Committed graph bb45bd1 stale; comparison found 24 commits with source/workflow changes. Read actual document_review, document_governance, document sync policy/workflows, matrix and governance fixtures; token/time totals unavailable. Main protection GET returned 403; Owner reports rule created, settings not verified. No local checkout available (DNS failure). This increment adds only detached-signature shadow helper and real disposable-key positive/negative fixtures plus documentation. No active gate, receipts, business, research corpus, workflow, release or production change. Candidate CI not yet verified; no new test pass claimed. Pending: trusted enrollment/execution boundary, atomic replay ledger and revocation, scope-specific operational checks, rollback, independent research, Graphify publication and all exact-head CI. Preserve existing receipts and draft.


### P17-DG continuation — shadow atomic ledger

Owner reports branch protection configured. Branch API confirms protected=true and required_status_checks enforcement_level=everyone, but contexts/checks are still empty; detailed protection GET remains 403. Exact 24f643699ddf9d371b49b437e9fab63e4b5de6bf completed 12/12 PR workflows, 10 successes and 2 document/Graphify failures. Document 47163469503/job 144457022458 lifecycle 35/35 in 0.116s, registry 15754668895; fresh graph 47163469426 artifacts 15754357255 (graph) and 15753303635 (fresh registry). Graphify committed bb45bd1 stale, 25 commits ahead; source review of document_review, document_sync, policy, existing tests and Graphify workflow; metrics unavailable/null. New shadow ledger implements atomic nonce consumption, epoch CAS, challenge revocation and signed rollback with isolated SQLite; no production or approval effects, no real trust root enrolled. Four new fixtures; exact CI pending. External protected runner and anti-rollback ledger storage, key revocation, scoped operational policy and actual P17 acceptance still required. No gate, workflow, existing receipt, research or production change.


### P17-DG exact 9e793a4 lifecycle failure and repair

Document run 47165399398/job 144463980642: 38/39 tests passed in 0.256s. The signed rollback fixture expected five history rows, but six are correct: enrollment, two migration challenge issuances, migration consumption, rollback issuance, rollback consumption. All preceding rollback/replay/state assertions passed. Replace the incorrect count with exact ordered event+nonce equality, including the stale challenge record; no history deleted or safety check weakened. Share structural payload validation between issue and consume, reject malformed bindings before storage, and add a negative fixture. Latest full CI pending; preserve original failure evidence. All active gates remain unchanged.


### P17-DG Graphify exact-branch repair candidate

Exact 456a0e2a9e3b5f47d9e0a43ffc62f8556b4369bd document 47165651249/job 144464879830: all 40 lifecycle tests passed in 0.295s; ordinary audit still fails seven review groups with no unmapped source, invalid references or unreviewed deletions. Retain failed 9e793a4 evidence. Existing Graphify publisher allowed improve/** only. Candidate extends only manual dispatch on exact P17 branch, retains PR auto build, existing fixed 32-case benchmark/fresh audit/build dependency and normal push. Adds P17-only actual remote-tip re-audit with main base check before generated publication and static regression; no receipt or release gate change. Do not dispatch until ordinary reviews resolved. Graphify formal publication, trusted Owner enrollment/storage/execution, full scoped governance and independent acceptance remain open. Source mapping already covers workflow and existing test. Candidate exact CI pending; no new pass claim.


### P17-DG exact job evidence and publication hardening

Candidate 3dcbfb86dce8b403e03c8078cc6b50b2a11ae1f2 document run 47166008158/job 144466162155 passed lifecycle tests (including exact branch workflow fixture), ordinary audit failed seven review groups, no unmapped sources or invalid references. Exact prior 24f6436 job inventory via Actions API: 37 jobs across 12 workflows, three expected skipped PR-only/paid/deployment jobs. Candidate adds fixed path+job+attempt+head checks and rechecks inventory, and verifies P17 publisher build base/audit and full historical Git checkout. All legacy gates unchanged; no approval, Graphify publication, branch protection mutation, paid call, deployment or merge. New exact CI pending. External trusted verifier and signed operational scope migration still incomplete.


### P17-DG scoped review shadow increment

Exact 150ecf5ceb2634d3ce3d8147972e6433ab593a8d Document 47166827654/job 144469099125: 44/44 lifecycle tests in 0.279s; ordinary audit still fails seven critical groups, no unmapped sources. Graphify 47166827768/job 144469101219: build, freshness/hash and 32-case comparison passed; ordinary audit failed, publish skipped; artifacts 15756835858 registry and 15754384391 graph. Implement separate signed owner-document-review namespace, atomic ledger ingestion, per-scope content/evidence/policy binding and historical revocation, distinct from policy migration and research. Add four real signature/transaction fixtures; candidate exact CI pending. No live receipts, no policy activation, no main/deploy. External trust and operational gate integration remain open.


### P17-DG integration of scope plan and same-group challenge CAS

Exact 72e93a05d3ded666bec4d938318212e60cb135ac Document 47167450739/job 144471335836: 48/48 lifecycle tests in 0.373s; ordinary audit still fails seven review groups, artifact 15756657888. Add integrated operational shadow plan to actual registry/summary, keeping original audit unchanged; add same-group review snapshot CAS and atomic read, three new fixtures. No real trust enrollment, receipt, gate relaxation, merge or deployment. New exact CI pending. External protected verifier, policy migration and signed scope evidence remain required.


### P17 exact cfa4fff and Owner review packet continuation (2026-12-04 Asia/Taipei)

Exact cfa4fff5faf1c3ca937311c67801dc9ddd8e4c2b: all 12 workflows completed, 10 success and 2 failures; main ec7dfe5154e844772f82be68978fc4851645ad58 unchanged; draft. Care 47169043432/backend 144477015074: 117/117 in 53.260s; P17_X04_COMPOSITE_DEV staff=2 exact_dates=3 states=3 solver_calls=0, full assignment checks 4 and scoped [3,1] in each state, full ms [0.54,0.51,0.49], scoped [0.39,0.34], [0.40,0.33], [0.38,0.39]; full urgent checks 8 vs scoped all-candidate [18,18], not directly comparable. Browser 47169043443/144477215635 41/41 in 270.926s; all four regions x seven widths; N3 47169043590/144477022167 98 captures, zero candidate overflow/small-target/axe violation/page errors, 585 incomplete observations all located, not manually resolved. Document 47169043556/144477015114 51/51 in 0.522s, ordinary review still fails seven groups. Graphify 47169043437/144477014370: fresh 181 source files, 3309 nodes, 7888 edges, source fingerprint 950cdb4d2039bd1f0cd89621557fdefb1c3d79c12a2eb2fce0ece0365a67db31; 32/32 locator and 7/10 related both before/after, median 36.845→40.758ms no speedup claim; artifact graph 15755589956, fresh registry 15757403817. Coverage not reviewed; protected weekly_schema and 07_EXPERIMENT review outstanding; strict N2/N3 remain unverified. Main branch API enabled and enforcement everyone, required contexts/checks empty; exact 37 job checks confirmed with duplicate frontend/backend/paired-analysis names. No real owner trust enrollment, migration, approval, merge or deploy.
- Candidate adds one unsigned Owner review packet to existing Graphify PR17 build using actual PR-event base/head, fresh registry, policy/scope and legacy bindings, unchanged errors, coverage/protected evidence; no additional workflow or real signature. Three negative/determinism/CLI fixtures; exact new CI pending. No receipt changes. Graphify-first stale bb45bd1→cfa4fff (32 commits ahead), transaction-safety index consulted, actual document_review, document_sync, document_governance, graphify_retrieval, workflow, policy/test source inspected; retrieval lines/tokens/time unavailable/null. External Owner-only key/independent verifier and anti-rollback storage still require real setup; packet is explicitly untrusted candidate evidence. No further CI reruns until actual changes.


### P17 exact e7fcfff and independent rollback-anchor candidate (2026-12-04 Asia/Taipei)

Exact e7fcfffc9d7319f1353ec9831c88ceb302c3e685 Document 47202084312/job 144596168964: all 54 lifecycle tests passed in 1.112s; ordinary audit failed seven review groups, strict remains unchanged. Graphify 47202084821/job 144596169840: build/validation/fixed 32-case comparison and actual unsigned packet export succeeded, ordinary and strict audit exits 1, publish skipped. Fresh registry/packet artifact 15772392665, graph artifact 15773716632; packet digest 44e5dc1f88fabb956ab226d19a6ac727418ce67e2655dca9adc2d86dbf48ae19, review_accepted=false, release_authorized=false. At observation nine workflows succeeded, two failed, N3 running; no full exact release claim. Current main unchanged ec7dfe5; required contexts/checks still empty. Add explicit separately controlled anchor candidate with genesis enrollment, digest of ledger state/schema, guarded writes/reads, irreversible signer disable, fault and concurrency fixtures. New CI pending. External independent monotonic persistence (not merely separate SQLite file), real Owner key, verifier/check identity, policy cutover and review evidence remain blockers. Key rotation/recovery not implemented, no synthetic owner approval or legacy bypass. Graphify-first bb45bd1..e7fcfff 33 commits ahead, stale transaction-safety topic used as a lead; actual review/ledger, fixture, policy, governance and workflow checked; retrieval lines/time/tokens null. No main or production change.


### P17 exact c59c290 and DG-T20/T25 candidate (2026-12-04 Asia/Taipei)

Exact c59c2908ff05d11b6e81a07ab4dd44ffc7058bef Document 47203387044/job 144600843357 ran 59 tests in 0.536s, all passed including five anchor fixtures; ordinary audit still fails seven groups; registry 15774410542. Graphify 47203386935/job 144600844522 validated fresh graph, fixed 32/32 and 7/10 comparison with medians 33.1195→35.6025ms, real unsigned packet 15773912803 digest c3ca1e266a7b85a63bf51c14183b3a826c8baaa24947f8a2b0a01354204e8ca8; graph 15773788282; ordinary gate failed, publish skipped. At observation 8 workflows success, 2 failures, browser and N3 in progress. Prior e7fcfff all 12 finished 10 success/2 failure. No trust enrollment, receipt, merge or deployment. Add real same-run fresh audit/packet comparison in existing Graphify workflow, separately usable recompute CLI and negative fixture; add 9-case paired governance development metrics fixture (including 256 contracts/128 changed paths); no gate relaxation. Candidate exact CI pending. Original three P17 specs rechecked; T22 genuine approval, T24 live migration, external independent reviewer and storage, physical accessibility and wider independent workload remain not certified. Graphify-first stale source and actual document_sync/governance/review/benchmark/tests and build workflow inspected, retrieval cumulative lines/tokens/time null. No new workflow or paid model.


### P17 exact 2e222fb paired metrics and transient layout repair candidate (2026-12-04 Asia/Taipei)

Exact 2e222fb95b88284fe2c714769a9aa5cea272a8bf Document 47204381284/job 144604407147: 61/61 lifecycle tests in 1.361s; paired nine development fixtures all pass, legacy unsafe reuse 6 vs shadow 0, unrelated review 1 vs 0, shadow UNKNOWN reason/groups 6 (not independently labeled, no historical unrelated incident claim). Large cycle 258 total contracts (256 cyclic), 128 changed paths, median wall 17.217→37.726ms, CPU 17.219→37.730ms, traced Python peak 209353→444028 bytes; 3 measured repeats, no model/GPU calls. Shadow adds measured overhead, no speedup claim. Seven ordinary reviews still fail. Prior c59c290 browser 47203386872/job 144600844058 FAILED: 40/41 test methods, 226.376s; actual persistent conflict width 768 transient region right 783.4375 >769, panel client 48, scroll 85, two outside controls. No product change in prior anchor commit, but do not dismiss as flake. Actual index.css/mobile.css/App.tsx/ResourcePage.tsx/browser fixture and stale frontend-layout topic inspected; suspected width transition across breakpoints, add desktop-only 76/240 max-width cap (final layout and manual animation unchanged) and strengthen reflow helper with immediate + three animation frames, direct mobile→1024 transition, rail bounds. Exact repaired CI required. Existing gates, all frozen data, receipts and business semantics unchanged. Owner independent trust/key, migration, actual protected/coverage reviews and full accessibility/independent tests remain blocked. Main not changed, no deploy or paid calls. Retrieval cumulative lines/time/tokens unavailable/null.


### P17 exact 2e8bddd and guarded SQLite namespace candidate (2026-12-04 Asia/Taipei)

Exact prior source 2e8bddd17cff8608f2d5482695adce5b50c286c8: 12 terminal workflows (10 success, 2 failure), 37 jobs (32 success, 2 failure, 3 skipped). Browser 47204890568/job 144606389168: 41/41 in 248.491s; four regions x seven widths and multi-frame checks pass, including prior 768px failure. Care 47204889979/job 144606214022: 117/117 in 72.868s. N3 47204890547/job 144606215838: 98 pairs, no observed candidate overflow/axe violations/small-target diagnostic/page errors, 585 incomplete observations not independently resolved. Document 47204889821/job 144606214736: 61/61 in 1.118s, seven ordinary reviews failed; Graphify 47204890560/job 144606215722 fresh artifact, 32/32 and 7/10, publish skipped. See PR comment 7392857760 for exact links. Prior evidence only.

Candidate hardening: a local isolated SQLite probe returned unqualified disabled=(0,) while main.owner_anchor_checkpoint disabled=(1,) with a same-name TEMP table; this is SQL namespace behavior, not an observed production attack. Guarded operations previously allowed TEMP schema, including a stale checkpoint hiding signer revocation. Require dedicated persistent connections with no TEMP objects or attached databases before anchor enrollment, guarded reads/writes and standalone signer revocation. New two development tests exercise stale TEMP checkpoint hiding revocation, TEMP ledger, attached/volatile stores and restoration of valid behavior after cleanup; exact candidate CI not yet verified. No change to ordinary/strict gates, legacy receipts, production data, paid model, source trust or release policy. No automatic migration or recovery. Graphify committed source bb45bd1 compared to prior candidate 36 commits ahead; stale transaction-safety lead, actual review code, governance fixtures and policy checked. Retrieval totals/tokens/time unavailable/null. Owner-controlled key, verifier and rollback-resistant persistence, branch protection check identity, real reviews/coverage/protected evidence, live migration, manual accessibility and independent research acceptance remain blocked. N2/N3 IN_PROGRESS; NF NOT_STARTED.


### P17 exact d8230a0 and planned signer rotation candidate (2026-12-04 Asia/Taipei)

Prior exact d8230a034d8f44e55e136ac297fcb6bc379aa713 Document 47246441182/job 144750789301: 63/63 lifecycle tests in 1.567s, both SQLite namespace tests passed. Ordinary audit failed seven review groups, coverage_reviewed=false; no unmapped source or invalid reference. Graphify 47246441359/job 144750789777 fixed 32/32 and 7/10; fresh graph artifact 15792438442 and unsigned packet 15792548094; packet digest 74313590072b2ec94954dfd537c69ff6e6b8170aec7e3fc0a277329242c53216, review_accepted=false, release_authorized=false; publish skipped. Workflow counts at preparation: {"failure":2,"in_progress":1,"success":9}. Earlier 2e8bddd exact browser and care evidence retained. Actual local isolated SQLite probe re-confirmed TEMP shadowing (unqualified disabled=0, main disabled=1); not a production incident.

Candidate planned key rotation only: canonical single Ed25519 identities, distinct rotation signature namespace, independently supplied expected payload and pinned old/new public trust, both signatures on exact current policy/epoch/anchor sequence/ledger digest, transaction locks and CAS. No reuse of historical signer pins or rotation nonces; all prior scope receipts and pending challenges become stale via epoch increment. Historical records and public proofs preserved. No change to ordinary/strict gates. Revoked/divergent stores cannot rotate; interrupted second commit fails closed, not automatic recovery. Three disposable-key fixtures cover successful new signer and retired key denial, invalid/stale/expired/disabled and injected second-commit outage. Exact new CI pending. Actual owner-controlled enrollment, independent verifier/anchor, compromised/lost-key and durable recovery procedure, signed policy migration, real reviews and complete P17/independent research remain blocked. Graphify source bb45bd1..d8230a0 37 commits ahead, stale transaction-safety topic, actual review functions, tests and authority map inspected; cumulative retrieval metrics null. N2/N3 IN_PROGRESS, NF NOT_STARTED; no paid models, live receipts, main write or deployment.


### P17 exact 8c7fd25 and read-only recovery inspection candidate (2026-12-04 Asia/Taipei)

Prior exact 8c7fd2564aa6a0b7f11dc662d5b98f4e9086ffe0 Document 47247371833/job 144753960021: 66/66 lifecycle tests in 1.154s, three rotation fixtures passed. Seven ordinary reviews failed; unmapped_changed_source=[], invalid_references=[], coverage_reviewed=false. Graphify 47247371858/job 144753961239 fixed 32/32 locators and 7/10 related both; median 34.11→40.806 ms (no speedup claim); fresh graph artifact 15795146127 and unsigned review packet 15795280680 digest afa3f30afcb6d2a68a2a0531b9c0b90396e7d6e3c4c13d600cd40ef2b85731ad, review_accepted=false, release_authorized=false; publish skipped. Prior workflow counts at preparation {"failure":2,"in_progress":1,"success":9}. Preserve prior exact evidence.

Candidate adds read-only recovery inspection CLI using persistent quiesced snapshots and an externally supplied exact checkpoint (seq/digest/pin/disabled). Reject stale/missing/invalid anchor, revoked signer, aliases, missing backups and integrity errors; compare logical ledger/backup digest and current signer. Matching backup is REVIEW_REQUIRED, never permission to restore or replay pending challenges. Open SQLite mode=ro/query_only, no restore or re-enrollment, exclusive new output file; divergent state returns nonzero. Three fixtures cover actual second-commit outage with matching backup and byte preservation, mismatches/revocation/aliases/missing file, CLI no-overwrite. Exact CI pending. No automatic repair, no recovery trust enrollment; lost/compromised key and actual recovery cutover require separate independent authority and durable monotonic storage. Graphify committed bb45bd1..8c7fd25 38 commits ahead; transaction-safety stale lead, actual review source/fixtures, contract and requirements inspected; retrieval metrics incomplete/null. N2/N3 IN_PROGRESS; NF NOT_STARTED. No gate, live receipt, main, production DB, paid API or deployment changes.


### P17 exact bae925b and classic protection identity diagnostic candidate (2026-12-04 Asia/Taipei)

Exact bae925b5d0c60d5c074a1cad835f3592f95e445a all 12 workflows terminal: 10 success/2 ordinary document-related failures. Browser 47248309577/job 144757157643: 41/41 in 283.864s, all four regions x seven widths, cancellation/stale/apply marker passed. Care 47248309538/job 144757156889: 117/117 in 53.777s; N3 47248309502/job 144757156995: 98 pairs, candidate overflow/small target/axe violation/page errors zero, 585 incomplete observations. Document 47248309625/job 144757157154: 69/69 in 2.529s, seven critical review groups failed. Graphify 47248309528/job 144757157501: fresh 32/32 and 7/10 related, unsigned artifact 15794644074 and graph artifact 15794724537; review_accepted=false, release_authorized=false, publish skipped. Candidate adds a read-only classic main protection diagnostic requiring an independently pinned positive App ID and exact check context, strict checks, admin enforcement, no force push/deletion, PR and explicit empty bypass actor lists. It does not change legacy/research gates, configure GitHub, post checks or attest independence/rulesets; missing API evidence fails closed. Two new synthetic tests pending exact CI. Actual externally controlled App/verifier/anchor, signed migration, real reviews, independent research and publication remain blocked; no source acceptance promotion, main or deployment. Graphify committed bb45bd1..bae925b 39 commits ahead; stale transaction-safety topic and actual review code/tests inspected, metrics incomplete/null.


### P17 exact 05d8f4f and explicit GUI fallback candidate (2026-12-04 Asia/Taipei)

Exact 05d8f4f1af472c6437415099baecc13da4e14099 all 12 workflows terminal: 10 success/2 ordinary document-related failures. Document 47253240205/job 144774030853: 71/71 in 2.055s including both classic protection tests; seven ordinary reviews still fail. Graphify 47253240184/job 144774031676: fresh 181 files, source fingerprint 7a547f3cefbbd512dd4b73edca06dcbe0ab61662f983085713be7dff293054a1, 32/32 and 7/10 related, no fixed locator regression; median 32.7515→36.6435 ms. Unsigned packet 15803039065 and graph 15801827398, same-run digest 262cae8c1231796aa62be70a79945fe401523ff9de3ed975fd19a4a92e90bafc; review_accepted=false, release_authorized=false. Browser 47253240234/job 144774031594: 41/41 in 261.072s, four regions x seven widths, cancellation/stale/apply marker passed; care 47253240320/job 144774031237 117/117 in 52.011s; N3 47253240212/job 144774030980 98 pairs, zero candidate overflow/small targets/axe violation/page errors, 585 incomplete observations. Actual historical protected files and coverage backlog recorded in PR comment 7399279949. Prior tests already include unknown cancel and new-employee GUI. Add one explicit first-test disposable DB real missing-applied-baseline fallback (assert absent baseline rather than delete it), actual fallback UI and no assignment write, employee preview/apply denial, unauthenticated preview, malformed and historical date rejection. No runtime change, no mocked solver or removal of existing tests; exact new CI pending. GUI real-local-specific UI and wider independent acceptance still open. Graphify committed bb45bd1..05d8f4f 40 commits ahead; stale browser-acceptance lead, actual backend local solve, frontend ResourcePage, auth middleware, test fixture and workflow verified; retrieval aggregate incomplete/null. Owner requested to provide read-only main protection/rulesets and independently generated public signing key only; never request private key or sign opaque digests. External verifier/App/monotonic storage, actual authorization, reviews, research and publication still blocked. No main or deploy, no paid models.


## 2026-12-05 — Adoption PR21 continuation
Candidate commits c9a3855 (14-factor preparation), a5c874e (native dog training, isolated DB), f7bc3da (human scoring and complete bundle), c790355 (opt-in manager API and UI), bbf52fa (cold-start contract), f37dead and 2443e2b (pinned dependencies in historical jobs), 31a56a3 (exact-base Graphify rebuild), be655b0 (independent real-data/native research workflow), ff93c4e (Taipei import date). At f7bc3da, care run 47401333319/job 145280230932: all 10 new adoption tests passed, existing cold-start retired-route assertion failed; repaired without deleting old route checks. At be655b0 document consistency 47402522588 and natural-language baseline 47402522682 success; research 47402522767 and remaining workflows queued at observation. No actual model accuracy, real import, external inference or enabled E2E acceptance asserted. Current candidate adds source-aware animal display notes, preserving legacy notes for other records. Training download/license verification, enabled API/GUI, raw item preservation in database, clinical task consistency, complete exact-head checks and Graphify publication remain open. Human categories and cosine vector are explicit engineering approximations; questionnaire uses original English questions. No production database, main, deployment or paid API changes.


## 2026-12-05 — PetMatch supersedes ManyDogs on PR21
Active direction: pinned historical PetFinder data, six-question manager page, 80 complete-case isolated demo, proxy-label XGBoost/RF/KNN experiment. Original training labels unavailable; exact reproduction blocked. Existing ManyDogs work is historical. No source download, real training, current CI, enabled browser or production deployment has been verified for this change. Graphify publication pending existing CI. No production writes or merge.


### 2026-12-05 — BIFOR original-source showcase continuation
- Seed 162; reference date explicitly supplied; all source photos/identities are original dataset labels, while breed (synthetic Mixed Breed, PetFinder code 307), age, sex, health, vaccination, deworming, sterilization, intake, feed and care estimates are simulated. No real clinical approval. The seed builder refuses incomplete 80 identities or existing databases; original image bytes reside once in SQLite. Native XGBoost is validated for all 80 before publication of the local isolated DB. A separate synthetic opt-in is required for current-row adoption filtering and ranking; existing reviewed and historical modes are unchanged. `SHELTER_BIFOR_SYNTHETIC_ACK=1` is not a production approval. No vector index or exact candidate display is claimed yet.
- Official archives acquisition is a bounded CI attempt; only audit metadata is uploaded, not images, database, or model weights. Cross-dataset biological identity and public deployment rights remain unverified. Local uploaded f(2) smoke: 59 identities × one photo, strict checkpoint load, finite unit 768-d vectors, 9.28 s CPU inference; checkpoint SHA-256 cceb7c464ab6fe7346a8627fabf3452fce1d3815a7d95f17fcb279036452b08c. Not an accuracy or full-gallery result.

### 2026-12-05 — SQLite-backed gallery candidate
- Initial offline index uses the pinned existing BIFOR checkpoint and 768-d preprocessing; run `python backend/bifor_showcase_index.py --db bifor-demo-showcase-local.sqlite3 --checkpoint bifor.pth --sha256 cceb7c464ab6fe7346a8627fabf3452fce1d3815a7d95f17fcb279036452b08c` with the app stopped and SHELTER_DB_PATH unset. Do not run on the original database. In the explicitly acknowledged synthetic scope, current gallery rows, photos and vectors are validated against digests and model version; the existing intake confirmation CAS and BEGIN IMMEDIATE transaction now persist accepted crops/vectors and maintain the same dog identity on readmission. Candidate image thumbnails are derived from the exact matched photo, with original SHA and provenance. Exact duplicate photos cannot be assigned to a different dog. Existing immutable gallery mode and original database are unchanged. Staff-added dogs are not automatically assigned a synthetic breed/eligibility review. Dynamic-gallery unit tests use fixture vectors; no actual full-gallery E2E or deployment claim.
- Previous seed source commit 05a5a1ea824055558a37a6f664cf4ec2c65d0590 passed BIFOR run 47529696390 (35 BIFOR + 4 coverage + 4 snapshot + 7 adoption showcase tests, 50 total, fixture browser success). Official source acquisition run 47529696448 downloaded both 11.67 MiB and 582.8 MiB archives; failed on unique 2723-target directory-root assertion. Diagnostic-only commit b7f4225fcc80e02d09788b2fc7d08e6180c17b98 prints layout and excludes __MACOSX roots without weakening count. Real source acquisition and new dynamic integration pending verification.

### 2026-12-05 — Official archive packaging confirmed
- Acquisition run 47530289512, job 145705705949: outer YT-BB-dog archive contains `YT-BB-dog/YT-BB-Dog.zip` (552204648 bytes) and `YT-BB-dog/YT-BB-Dog_random_bckg.zip` (64208554 bytes). Only the original nested archive is eligible; the background-augmented test copy is excluded. Still require exactly 2723 upstream target folders, 59 Sibetan source identities and 80 unique selected labels. CC BY 4.0 attribution includes the BIFOR paper and YouTube-BoundingBoxes paper; source-only generated DB artifact contains no weights or original shelter records. Official weight download and strict previously pinned SHA-256 comparison are separate functional verification; all-photo embeddings and one held-out-crop Top-5 query per source label are functional coverage, not real-world model accuracy. No public production activation.
- Dynamic intake can explicitly confirm an already active dog without creating a new stay, preserving identity and care state, while appending verified photos in the existing transaction. Exited candidates still use the existing readmission rule. Candidate review displays submitted photos and matched crop previews. Gallery scans stream photo bytes instead of collecting all BLOBs. No actual latest-CI or deployment success claimed before evidence.

### 2026-12-05 — Verified original YT split layout
- Run 47530610167/job 145706714776 confirmed actual inner image layout `YT-BB-Dog/train/<identity>/<image>` (2000 folders), `YT-BB-Dog/test/<identity>/<image>` (723 folders). The previous single-root assertion failed; update source parser to preserve original split in provenance and reject duplicate raw identity labels across splits. Audit all 2723 and prefer held-out test labels for the remaining 21. Not a proof of independent research validation. The augmented dataset is excluded. Current all-80 source and native CI remain pending until this exact code runs.
