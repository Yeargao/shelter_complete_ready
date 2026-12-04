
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



### P17 follow-on browser acceptance scope
Exact 371ee7218882b02a969a00c9ee696e2c4c808900 care [47145811958/job 144393389176](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47145811958/job/144393389176) passed 116 weekly tests in 72.815s. New markers: P17_IMPACT_CANDIDATE_DEV fragmented_rejected=1 unknown_not_certified=1 manual_repair=1 unrelated_conflict_retained=1 solver_calls=0; P17_IMPACT_CONCURRENT_DEV one_commit=1 one_stale=1 event_once=1 assignments_preserved=1; P17_IMPACT_OVERRIDE_DEV default_zero=1 override_preserved=1 legacy_rejection=1 readonly=1. Graphify 47145812385: fresh graph 178 files/3182 nodes/7553 edges, 32/32 static locators and 7/10 related unchanged; artifact 15747060712, fresh registry 15747975081. Still blocked by four document reviews; no bypass/publication or release. Added explicit seven-width open-state reflow and focus checks for ordinary long-text answers, schedule cards, staff impact preview and persistent reminder; separate actual Chatbot direct-cancel, stale and apply browser case after GUI-only regression. These are new tests, pending exact CI; no claim of contrast/physical device/spoken screen reader certification.



### P17 continuation — exact source 76ce4871 (2026-12-03 UTC)
- All 12 PR workflows completed: 10 success, 2 failure. Browser [47144072872/job 144387138709](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47144072872/job/144387138709): Ran 38 tests in 239.746s, OK, including exact resource-conflict ID disappearance and real API verification, original schedule handoff and last GUI apply regression. N3 [47144072826/job 144387138054](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47144072826/job/144387138054): 98 pairs, candidate overflow/small targets/axe violations/page errors 0; 585 incomplete nodes located; drag success. Other functional workflows success, including care 47144072827. No physical device or spoken assistive technology certification.
- Document 47144072802 and Graphify 47144072887 failed four source-bound reviews semantic/care/n3/amendment; no invalid references or unmapped sources. Graph static locator 32/32 and related 7/10, no regression; publication not established. Existing recorded receipt-write restriction and improve/** publisher branch condition remain. No bypass or merge.
- Follow-on implementation addresses D-03 incomplete occupied interval evidence: remaining capacity is not a confirmed free slot when an existing assignment has no valid interval; expose unknown_time_days, keep valid compatible days separate. Added deterministic HTTP tests for fragmented time, unknown time, manual repair preserving unrelated conflicts, scoped/full agreement, daily overrides vs default zero, legacy 409 rejection and concurrent staff CAS. New source and exact CI pending; do not infer pass from prior evidence. No paid calls or release authorization.

## 2026-12-03 — P17-B/C/D addendum implementation

- Source attachment P17_Chatbot_Resource_Impact_Addendum.md SHA256 cdee756096e4f5bce8ae8fe52374176f86d2862a0c854572f1550873b27d49f9, same PR17. Pre-addendum 0a2715ff2d7208be88e34b46cec737352b783500 10/12 workflow success, 37 browser tests. A retained; B typed cards/confirmed state, C deterministic pre-save impacts/confirmed setting saves, D shared recomputed reminders.
- Source c5ca0da, 540576b, 2af718e, 8d5886d1e8c598a4dc9c4f4659648f3f44b7ad73. Reuse existing staff-change trigger; new staff creates a single event, CAS protects previews, current future assignments and actual daily overrides, individual on-time candidate gaps, no automatic solver or placement. Added start eligibility guard via existing placement_diagnostics. No frozen data, clinical reports or release change.
- Exact 8d5886d1e8c598a4dc9c4f4659648f3f44b7ad73: care 113/113 weekly, three added HTTP fixtures passed; frontend build passed, 8/12 workflow success, browser/N3 in progress at observation, Document/Graphify fail four source-bound reviews. Graph fresh 178 files, 3175 nodes/7535 edges, 32/32 and 7/10 related unchanged. Docs reconciled, receipts unchanged due prior restriction. Matrix records partial scope; no final acceptance or deployment.

## 2026-12-03 — P17 continuation and exact CI evidence

- Exact b12e23068b6b786f5e418eb91178da409dd8a399: 10/12 workflows success. Browser 36/36 in 110.795s including new real local GUI preview/cancel. N3 98 pairs with zero candidate observed overflow/small targets/axe violations/page errors, 592 incomplete nodes; no manual certification. Document and Graphify failed only semantic/n3/amendment source-bound reviews; actual active branch and PR now match.
- 31d1b66063f12054e06efc368e43ffefc4f283da: additional double-confirm guard, stale GUI apply invalidation and real mobile apply/409/duplicate/enum test. No backend or frozen change. Fresh graph build verified (178 files, 32/32 symbol and 7/10 related leads unchanged), artifact 15736745319; publication blocked. New exact CI pending.
- Reconciled three impacted managed documents to the actual GUI/API boundary and logged limitations. No receipt edits due existing restriction; no gate bypass. P17 branch prefix is outside publisher policy; retain draft PR and document blocker. No paid calls or deployment.

## 2026-12-03 — P17 GUI local rescheduling (development candidate)

- PR16 verified merged; base main ec7dfe5154e844772f82be68978fc4851645ad58. Created branch p17/gui-local-rescheduling and Draft PR #17.
- Reuse existing POST /api/schedule/preview with explicit strategy/priority_policy and existing apply/cancel flows; GUI defaults remain global/coverage_first. Store request provenance by day, display actual local/global/global_fallback and counts with missing values distinguished from zero; block mismatched preview confirmation and preserve Chatbot handoff. No backend solver, schema, workflow, frozen data or model changes.
- Source commits cc4e296, 507881d, a993908. Added real browser HTTP local preview, query assertions, response diagnostics, policy mismatch, cancellation, unchanged fixture assignment and no chat/apply request checks. Test execution pending; do not claim full GUI-01..15 acceptance. Graphify publication and source-bound document audit pending.
- Optional manual affected-set phase excluded; no release authorization or production/paid-model activity.

## 2026-12-03 — PR16 substantive content and scope review

## 2026-12-03 — T01 duplicate active-field repair

- Exact afc2b15685e24da0d7586cee11e4d104646a3db2: 12/12 PR workflows ended 10 success/2 failure. Chat 47099410971/backend 144228902317 success (123 tests in 11.922s; CORE_KNOWLEDGE_TRANSITIONS_DEV public_outcomes=28 matched=58 abstained=8 slash_equivalents=2 roles=2 model_calls=0 db_unchanged=1). N3 47099410812/responsive 144228901951 success: 98 pairs, zero candidate overflow/small-target/axe violations/page errors; manual-review inventory 563/563 baseline and 613/613 candidate located, zero unlocated; no manual conformance. Research 47099411047 success. Document 47099410931/job 144228918689 and Graphify 47099410926/job 144228903009 actually report six source-bound review errors AND duplicate active checkpoint field: Active branch. Fix only the duplicate prose label (preserve its content and canonical active fields); no receipt, gate, workflow, runtime, corpus or acceptance change. User requests only these two gates next. Fresh build fingerprint db11f491ef13b54d92e771f824ba33542e502f35734216eddbce6d11902bec8f, 176 files/3093 nodes/7350 edges, 32/32 symbol and 7/10 related both before/after; publish skipped. Committed graph still bde1b382; compare to afc2b15 ahead 108, 248 changed paths including generated/doc files; stale workflow-graph topic as navigation, actual active_state validator and both workflows inspected. Retrieval cumulative lines/tokens/time null. Six formal reviews still require authorized maintainer; no override of earlier receipt-write restriction. No main merge or new provider deployment.


## 2026-12-03 — T13 normalization repair and N3 manual-review inventory

- Exact 24eab35d005c28e0e36cf87340ed0ca748c705b6 Chat 47098684484/backend 144226385266 FAILED: 123 tests in 14.493s, new transition matrix expected found but received not_found for 健康問題追蹤狀況未改善／惡化的下一步. No success marker. Actual chat_intent.normalize NFKC maps fullwidth slash to ASCII before chat_agent passes event.text; knowledge lookup compared an unnormalized canonical title. Repair reuses chat_intent.normalize only for exact conditional-query comparisons; canonical answer/source/hash, read-only scope, roles and existing grammar unchanged. Keep all original 64 HTTP assertions; add two explicit halfwidth forms (58 found, eight abstentions expected). No runtime clinical or write change. Exact repaired CI pending.
- N3 candidate: actual capture_n3_ux.py only saved counts for axe incomplete. Preserve existing integer count, additionally capture selector targets (isolated fixture only, no HTML/text), compare_n3_ux.py emits diff/manual-review-inventory.json with each page/width/rule and observed/located/unlocated counts, reconciles totals; old count-only artifacts explicitly unlocated. No UI, workflow or existing thresholds changed. 6496300 N3 job 144199915046 had 98 pairs, incomplete 563→613, zero candidate axe violations, baseline/after navigation median 803.035→842.025ms. No manual certification or speedup. Exact candidate CI pending.
- Graphify 24eab35 fresh fingerprint 8115abd9a81fb429f249e6db7b6c90e5b192cc19efa93639f978f089f2e8f44f, 176 files, 32/32 and 7/10 related unchanged; six ordinary reviews still required, publication skipped 144226748716. Actual unmapped_changed_source=[], invalid_references=[], coverage_reviewed=false. Graphify-first stale browser-acceptance/function-registry leads and actual chat_intent/agent/extensions, care rule, draft test, capture/compare and N3 workflow checked. Cumulative retrieval metrics null. No receipt writes, frozen changes or paid calls.


## 2026-12-03 — T13 literal transition matrix

- Exact 649630097b562d3a9a1585a332aa7f990871eb36: all 12 PR workflows completed, 10 success/2 failure (Document 47091091013, Graphify 47091091346); Care 47091091112, Browser 47091090925, N3 47091090992, Research 47091091114 now success. Actual document job 144199914074 reports six critical reviews (semantic/care/retrieval/sync/n3/amendment), unmapped_changed_source=[], invalid_references=[], coverage_reviewed=false, unreviewed_deletions=[]. No formal PR reviews. main e204bed72d4729ed1b3a18a987824302b275f6ec unchanged at inspection; PR16 Draft. No release or receipt writes.
- T13 development candidate: literal public transition oracle for 28 outcome branches, paired caregiver/manager HTTP forms (56 expected found) and eight wrong-result/appended-action abstentions. Verify exact text/source/content hash, no command, trace/read-only, zero model calls and full isolated SQLite dump equality. Source-informed, not independent blind or approved external SOP. No runtime, workflow, protected corpus, policy, threshold or production changes. Graphify source bde1b382..6496300 ahead 106, 31 changed backend/tests/scripts paths; function-registry topic used as stale navigation, inspected chat_extensions, chat_agent, chat_telemetry, care_workflow, chat_workflows and draft tests. Cumulative source lines/tokens/time null. New exact-head CI pending; all parent requirements remain PARTIAL/BLOCKED.


- Exact 59c82f3f9d9f05f47f21f2c746968fe89cdff73d: all 12 workflows ended 10 success/2 failure (Document 47088446414, Graphify 47088446451). Care 47088446617/backend 144190692609: 110 weekly 53.176s, 308 aggregate; CORE_HTTP_REPORT_RACE_DEV four pairs, two move/two report winners, four rollbacks, four eventual reports, no unsafe double commit. Chat 47088446372/backend 144190691742: 122 drafts 14.106s, prior T02/T06/T07/T08 markers. NLU candidate 47088446420: 180 executed, intent 139/235, macro-F1 .632069, case intent 81/180, function 41/72 observable of 180, unsafe 0/180. N3 47088446370: 98 pairs, candidate zero observed overflow/targets/axe violations/page errors, 613 incomplete nodes; 33 browser tests 47088446483. Amendment 47088446419: 151 contract and three offline 189/189 all safety true. Graphify fresh 176 files/3088 nodes/7341 edges, static 32/32 and 7/10 related both before/after, no regressions; publish skipped due to six source-bound reviews. T04/T12 development child PASS; full parents PARTIAL.
- Scoped substantive review at exact 59c82f3; read six managed docs, compare actual registry, selectors, date grammar, telemetry, care graph/writers, photo and duration authority, UI handoff, amendment submit/preview/apply, document_sync evaluate/final_errors, workflows and exact CI logs. Correct historical event date/final-commit wording and clarify amendment preview metadata write. Add current metrics and limits to six managed docs. Actual fresh audit unmapped care_photos and duration diagnostic; map only additive real dependencies to care/amendment and existing tests. No receipts, gates, workflows, business code, protected corpus, data or independent certification changed. Stale committed Graphify bde1b382..59c82f3 ahead 105; function-registry and transaction-safety leads only, exact sources checked. Cumulative retrieval counts/time/tokens null. New candidate CI pending; actual formal review/coverage/protected reviews and research remain open.

## 2026-12-03 — T04 HTTP report/assignment concurrency

- Exact 1c4413dc5fadd02f090853ae7b0ee4e9b5d06c4a all 12 workflows terminated 10 success/2 failure (Document 47086838445, Graphify 47086838290). Care 47086838178/backend 144185061088 passed 109 weekly in 58.174s; CORE_EXACT_SHIFT_DATE_DEV parser_equivalence=1 invalid_grammar=4 missing_baseline=1 wrong_or_unknown_date_rejected=1 role_denied=1 exact_event_types=2 stale_apply_rejected=1 consumed_baseline_rejected=1 model_calls=0. T12 child PASS, parent PARTIAL.
- T04 candidate: four seeded actual HTTP report-vs-reassignment races, independent finite endpoint-pair oracle; injected last-event SQL failure with full DB dump equality; verified receipt ownership/retry/idempotency, one active report/event and child state. Nondeterministic winner, no claim both winners occurred. No runtime, schema, policy, frozen data or CI changes. Graphify stale bde1b382..1c4413d ahead 104, transaction-safety index and actual weekly_schedule placement/report writers and tests verified. Retrieval totals null. Exact CI pending. External review restriction remains; no receipt writes or bypass.

## 2026-12-03 — T12 explicit affected shift date

- Exact b1eef2376fd2fab3bc48e5de47add1aff5ef688c all 12 workflows completed: 10 success/2 failure (document 47085166282, Graphify 47085166650). Chat 47085166390/backend 144179149919 success 122 drafts 12.718s: CORE_ADMIN_RULE_RECEIPT_DEV cases=5 stable_rules=4 preview_rejected=5 confirmation_rejected=5 middleware_masked=5 wrong_session_masked=5 rollback_unchanged=5 correlated_cancellations=5; CORE_TYPED_EXPIRY_DEV signed_read_barriers=2 independent_expirations=2 late_publications_rejected=2 expired_replays_rejected=2 drafts_created=0; CORE_GENERATED_TASK_ID_DEV denied=13. Care 47085166844/backend 144179153924 success 108 weekly 70.081s/306 aggregate executions; CORE_GRAPH_CLINICAL_SCOPE_DEV observed_attestation=1 verified_fact=1 contradictory_report_omitted=1 identical_reinsert_unknown=1 false_edges=0 read_only=1. T02/05/06/07/08 child PASS, parent PARTIAL. N3 and research workflows passed, not full acceptance.
- T12 candidate: opt-in explicit 班表日期 condition for leave/shift only, distinct from rolling start, exact known ISO date within selected seven days, require all event kinds after selected baseline for that date; null legacy and other days cannot satisfy. Reject urgent/date combination and unsupported modifiers. Preserve original unqualified event presence semantics, same solver all current constraints, no model or auto-apply. Date-specific publication rechecks captured revision or exact resource population revision; apply uses existing revision/baseline/session checks. Real HTTP test missing baseline, role, invalid grammar, date-equivalence, other-day/null rejection, precise counts, read-only business snapshot, stale apply and consumed baseline. Graphify stale bde1b382..b1eef23 ahead 103; function-registry/workflow-graph leads, actual chat_extensions, weekly_schedule, chat_agent, chat_intent, tests; retrieval totals null. Exact CI pending.

## 2026-12-03 — T02/T07 middleware boundary test repair

- Exact d318af5b60bac4347485ba0ec89636b18dddda8d Care 47083827910/backend 144174461862 success: 108 weekly, 306 aggregate executions; CORE_GRAPH_CLINICAL_SCOPE_DEV observed_attestation=1 verified_fact=1 contradictory_report_omitted=1 identical_reinsert_unknown=1 false_edges=0 read_only=1. T05 child PASS, parent PARTIAL. Exact 5f63dbc52e55677dfc93d96b58cf0389912918d8 Chat 47084429523/backend 144176555554 FAILED (122 drafts, five subtest KeyError X-Decision-Trace). The middleware correctly denies staff before the admin handler; original test incorrectly required a handler trace on that 403. Its unconditional marker is not acceptance evidence. T06 expiry marker observed but whole Chat job failed. Repair tests explicitly assert middleware generic 403/no trace/no rule plus independent manager wrong-session handler 409/masked trace, unchanged snapshots at both layers, and emit successful marker only after all five cases pass. No runtime, RBAC, threshold or frozen dataset change. Exact repaired CI pending.

## 2026-12-03 — T02/T06/T07 admin validator receipts and typed expiry

- Exact 074c772bf8270e6f70a776e299088df390571c15 Chat 47083572202/backend 144173565836 success, current regression 11 tests and draft 120 tests in 11.349s; CORE_GENERATED_TASK_ID_DEV denied=13 identical_reason=1 owned_legacy=1 note_not_selector=1 ordinary_date_not_selector=1 model_calls=0. Historical diagnostic failures are not current gate evidence; paid real Gemini skipped. T08 child PASS parent PARTIAL. T05 candidate d318af5 still awaiting exact Care result.
- T02/T07 candidate: preserve existing admin apply_action validation behavior and add four stable rule headers (field set, field value, deworm date scope, future vaccine date); trace allowlist scoped by actual function/status, no arbitrary rule or unauthorized correlation. Real HTTP preview/confirm using five deliberately invalid disposable stored candidate cases, full business snapshot unchanged, masked unauthorized/rejected receipts and correlated cancellation. T06 candidate: two real signed-read concurrent barriers (read-only plan and final correction), independently commit session expiry without version change, reject late publication/replay and create zero drafts. No new business rules, writers, data, policies, model calls or frozen edits. Graphify stale bde1b382..d318af5 ahead 101; function-registry/dialogue-state/transaction-safety leads; actual chat_agent, chat_telemetry, chat_intent and draft test sources inspected; cumulative metrics null. Exact CI pending.

## 2026-12-03 — T05 clinical/report graph scope candidate

- T08 repaired candidate 074c772bf8270e6f70a776e299088df390571c15 pushed normally; first failure and real 13-rejection marker retained; latest repaired CI pending. No independent acceptance.
- T05 candidate: current graph report projection now requires the current task state done, consistent with current_edges and clinical correction scope. A contradictory imported pending task with active historical report is counted unknown, not a projected report/version/clinical edge. Real HTTP vaccination-record submission/manager verification plus independent literal node/edge identities, attestation vs verified flag, contradictory state, identical-value delete/reinsert (disposable test only) and traversal/RBAC/read-only snapshots. Reuse clinical origin sequence authority; no new business writer, no production deletion. Graphify stale bde1b382..074c772 ahead 100; workflow-graph/transaction-safety leads, actual graph, journal, clinical_record_correction, care_recovery, report_history and tests inspected; cumulative metrics null. Exact CI pending.

## 2026-12-03 — T08 evaluation adapter compatibility repair

- Exact cd85316b6bdff5f52837876e4fddb693b12b693b Chat 47083228829/backend 144172352886 FAILED: regression fixture SimpleNamespace lacks TASK_CATALOG, causing 28 existing dialogue cases to fail; new real HTTP CORE_GENERATED_TASK_ID_DEV denied=13 identical_reason=1 owned_legacy=1 note_not_selector=1 ordinary_date_not_selector=1 model_calls=0 observed. Repair uses care.RULES only when evaluation adapter lacks TASK_CATALOG, production retains full catalog; no frozen data/test/threshold changes. Re-run all exact-source gates before acceptance.

## 2026-12-03 — T08 generated task selector candidate

- Exact c78a9eceef4a5d6148b9a124bf6dc10060a045c4 12 workflows completed: 10 success, document 47080736270 and Graphify 47080736250 failure. Care 47080736182/backend 144163679999 success, 107 weekly 69.947s/305 aggregate executions. T10 exact boundary 32 expanded 32, 33 expanded 0, both global fallback; paired observable vectors [-1,-34,0,0]/[-1,-37,0,0], solver ms global/local 4122.52/7138.38 and 3689.43/3848.55. T03 remote synthetic marker six puts, two SQL rollbacks, two references, three unresolved objects, zero deletes; both child PASS, parents PARTIAL.
- T08 candidate: recognize actual rule (animal:catalog label optionally @date), readmit, health-event, UUID, recursively wrapped carry/followup and UUID collision suffix IDs in report subject only. Compare entire recognized ID set to today's authenticated own candidates, not global lookup; maintain same generic rejection and existing exact imported-ID matching. Add 13 denied known/unknown imported ID shapes, owned legacy and note/date distinction tests. No new writer, no model or production data. Graphify stale bde1b382..c78a9ec ahead 98, 34 source paths; dialogue-state/semantic-parser leads and actual main.build_tasks, weekly_schedule.populate, report_reversal.child_id, chat_agent, chat_intent, fixtures inspected. Cumulative line/token/elapsed null. Exact CI pending.

## 2026-12-03 — T10 initial population fixture repair

- Exact bbf6f66359a065127a496aa38b2c14616c16c251 Care 47080146712/backend 144161644264 FAILED: 106 weekly tests, two new T10 cap fixture failures (3,32,36) != (1,32,34), (3,33,37) != (1,33,35). Actual boundary counts 32/33, expansion 32/0, but first week read before vaccination/deworm fixture setup created unrelated tasks. Candidate moves the first population after health evidence initialization, preserves every original assertion, no runtime changes. Re-run exact CI; do not mark T10 passed. T03 synthetic remote photo candidate 6867a98 still pending at observation.

## 2026-12-03 — T03 synthetic remote photo failure boundary candidate

- T10 candidate bbf6f66359a065127a496aa38b2c14616c16c251 Care 47080146712/backend 144161644264 still running at last observation; new boundary tests not accepted. T12/T13 development children passed at exact source as recorded.
- T03 candidate: actual report/amendment HTTP and SQLite rollback paths with isolated in-memory synthetic versioned object provider; pre-put rejection, persisted put/lost acknowledgement, actual post-put SQL failure on each writer, committed references, duplicate replays and unrelated-object preservation. All unreferenced keys are unresolved, not authorized deletions. Actual provider version persistence, ownership and authorized offline reconciliation manifest still missing. No real network/store/DB, no runtime change or cleanup. Graphify stale bde1b382..bbf6f66 ahead 96; transaction-safety leads and actual care_photos/weekly_schedule/report_amendment/test code inspected; retrieval totals null. Exact CI pending.

## 2026-12-03 — T10 actual resource boundary cap candidate

- Exact 38dea45a043c130b7f955f50b7619472db9641c3 Care 47079267319/backend 144158567296 success: 104 weekly in 49.238s, 302 aggregate executions. CORE_SHIFT_DATE_PROVENANCE_DEV legacy_unknown=1 inside=2 outside=1 missing=1 migration_repeats=2 rollback=1 model_calls=0. T12 date child PASS; one old browser run cancelled after newer source, other gates not all accepted. Exact d75451a400d50550da277781f5db3507ae383335 Chat 47079587350/backend 144159689136 success: 119 drafts in 7.284s, CORE_KNOWLEDGE_SOURCE_VERSION_DEV known_cases=4 alias_stable=1 unavailable=1 denied_or_unknown=2 untrusted_path_ignored=1 model_calls=0; real Gemini skipped. T13 source child PASS; external SOP and independent acceptance absent. Current d75451a last observation 5 success/2 failure/5 in progress.
- T10 candidate: two actual HTTP local/global paired synthetic workloads with precisely 32 or 33 occupied movable boundary tasks across four/five daily shifts, one unassigned urgent task with genuine post-baseline event, separate movable veterinarian task, fixed task and out-of-window task. Both cases must fall back when full on-time coverage is impossible; 32 allows one bounded expansion; 33 exceeds cap. Check SQL preview snapshot, committed occupancy, fixed/outside rows, stale alternate apply; log actual vector/status/latency/movement without requiring timing-independent optimum equivalence or claiming a speedup. No runtime, policy or frozen changes. Graphify stale bde1b382..d75451a ahead 95; workflow-graph/transaction-safety leads and actual weekly_schedule solver/local expansion/task/shift/test code inspected; retrieval totals null. Exact CI pending.

## 2026-12-03 — T13 observed runtime source file hashes candidate

- T12 parent source 38dea45a043c130b7f955f50b7619472db9641c3 pushed normally; Care 47079267319/backend 144158567296 still running at last inspection; do not treat candidate as passed. Previous 422fb8e exact 10 success/2 failure.
- T13 candidate: supplement found knowledge receipts with observed SHA256 bytes of actually cited allowlisted runtime source files (care_workflow.py/chat_workflows.py), keep original passage hash and role filtering; missing/packaged file null, unknown paths ignored, denied/unknown receipt unchanged. Four real HTTP cases, alias equivalence, absent source, denial/unknown and untrusted path tests; full isolated SQL snapshot and zero model calls. File hash is not Git SHA, proof of loaded code or independent approved historical SOP. No additional corpus or write permissions. Graphify stale bde1b382..38dea45 ahead 94; function-registry/workflow-graph leads, actual chat_extensions, chat_workflows, care_workflow, telemetry, tests and guide inspected; cumulative retrieval metrics null. Exact CI pending.

## 2026-12-03 — T12 shift date provenance candidate

- Exact 422fb8ea579df5b93205cbbac1503a72b123d24c: 12 workflows terminated, 10 success/2 failure (document 47077730445, Graphify 47077730421). Care 47077730428/backend 144153250699 success, 103 weekly in 35.442s, 301 aggregate executions. CORE_REAL_SOLVER_BUDGET_PAIRS_DEV six real previews, two FEASIBLE with actual UNKNOWN rest phase at 0.1s, four OPTIMAL at 0.5/1s; 4 urgent assigned each, 24 fixture reserved quarters including fixed, no overlap; solver ms 103.11/103.10/180.83/225.71/171.44/226.40. T09 child PASS, parent PARTIAL; not representative or timeout attribution.
- T12 candidate: shared weekly schema adds nullable shift_day to existing weekly_events, idempotent additive migration without backfill; daily shift writer binds actual route date in same transaction. Existing required event presence and solver scope unchanged; authorized chat previews report aggregate in-window/outside/unknown counts for requested leave/shift only, preserve legacy event assertion and clarify no date-limited solver. Test real old-schema migration, exact writer dates and unknown legacy row, out-window evidence, denied role/read-only snapshots and SQLite event insert rollback. No new writes beyond existing event record; no production migration, no automatic apply, no frozen data changes. Graphify bde1b382..422fb8e ahead 93, stale; workflow-graph/transaction-safety leads plus actual weekly_schema, weekly_schedule, chat_agent, tests; retrieval totals null. Exact CI pending.

## 2026-12-03 — T09 real solver budget pairs candidate

- Exact d08dcfb3560929e16a5e1cd7071cc4c414d71096 Care 47077269613/backend 144151663833 success: 102 weekly tests in 49.745s, 300 aggregate executions; CORE_REPORT_REASSIGN_STAY_DEV rejected=5 read_only_previews=3 idempotent_replays=1 committed_reports=2 stay_transitions=1. T04 reassignment/stay child PASS, full parent PARTIAL. Exact observed 6 success/2 failure/4 in progress; Document 47077269806 actual log still six required reviews.
- T09 candidate: six genuine CP-SAT HTTP previews on identical isolated 18-movable/one-fixed synthetic tasks, two existing priority policies at three equal requested budgets (0.1/0.5/1.0 seconds). No solver mock, no actual production data; record observed status, phase bounds/gaps, HTTP vs solver elapsed, fixture occupancy/capacity/urgent coverage and aggregate objective vector. Do not infer timeout termination solely from UNKNOWN/FEASIBLE or claim a wall-clock bound or general superiority. No runtime, policy, schema or acceptance change. Graphify stale bde1b382..d08dcfb (source changed), workflow-graph/transaction-safety leads and actual solver/preview/quality/test sources inspected; cumulative retrieval metrics null. Exact CI pending.

## 2026-12-03 — T04 reassignment/stay receipt sequence candidate

- Exact 02375369c055bbffcd244efae5c6441b8f68a805 Care 47076043191/backend 144147421879 success: 101 weekly tests in 37.401s; CORE_LOCAL_PHOTO_CRASH_DEV phases=3 unreferenced_after_precommit_exit=1 committed_reference_preserved=1 integrity_ok=3 cleanup_attempts=0. T03 local crash child PASS; remote reconciliation remains PARTIAL. Latest observed 9 success/2 failure/1 in progress (N3); exact main unchanged.
- T04 candidate: actual HTTP report preview, role reassignment, cross-actor/stale/tampered receipt rejection, idempotent replay, exit/readmission and fresh report for a new task; complete SQL snapshots for rejects and previews, literal state and report preservation checks. No runtime/schema/policy changes. Candidate assertions are not measured evidence until exact CI. Full multi-seed independent oracle and concurrency coverage still incomplete. Graphify stale bde1b382..0237536 ahead 91, transaction-safety/workflow-graph leads; actual weekly_schedule revision/placement/report and existing HTTP test inspected; cumulative lines/tokens/elapsed null.

## 2026-12-03 — T03 local hard-process-exit evidence candidate

- Exact 1a69e096146c685beb7e7dab700efad478bce398 Care 47075206314/backend 144144523545 success: 100 weekly tests in 46.750s, 298 aggregate executions; CORE_GRAPH_LEGACY_ONLY_DEV unresolved_links=1 inferred_edges=0 restored=1 read_only=1. T05 legacy-only diagnostic child development PASS; parent PARTIAL. Latest inspected previous workflows 7 success/2 failure/3 in progress; recheck.
- Exact 78eb4b50eecc0edc616c057de0fc4da37097c211 Chat [47075552811/backend 144145732217](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47075552811/job/144145732217) success, 118 draft tests in 12.498s. `CORE_REPORT_RULE_RECEIPT_DEV real_rule_rejections=2 unauthorized_masked=2 unknown_rule_omitted=1 business_writes=0`. T07 rule receipt development child PASS; parent PARTIAL. Real Gemini skipped. Last checked 6 success/2 failure/4 in progress.
- T03 candidate: real isolated child-process os._exit at before-save, after-save/before-commit and after-commit using existing local photo writer and disposable SQLite evidence table; independently inspect actual file bytes, reference counts, integrity and unrelated file preservation. No runtime change, no HTTP/distributed/remote crash claim, no production storage or automatic deletion. Unreferenced object must remain unresolved ownership. Graphify stale bde1b382..78eb4b5 ahead 90, transaction-safety and actual care_photos/weekly_schedule/test source inspected; cumulative retrieval lines/tokens/elapsed null. Exact CI pending.

## 2026-12-03 — T07 actual confirmation rule receipt candidate

- T07 candidate: report confirmation exception receipt copies only the two known stable explicit-dose rule IDs from the real 422 validator, never arbitrary headers, identifiers or inferred transaction success; unknown rule and unauthorized 404 remain masked. Two actual isolated invalid-payload confirmations, two unauthorized confirmations, one synthetic unknown header, full SQL snapshots and pending cancellation; not general trace coverage or independent research. Graphify stale bde1b382..1a69e09 ahead 89; function-registry/transaction-safety leads, actual chat_telemetry/chat_agent/chat_drafts/care_workflow and tests inspected; cumulative retrieval lines/tokens/elapsed null. Exact CI pending.

## 2026-12-03 — T05 legacy-only support diagnostic candidate

- Exact 759d6637189cd253ea3fb2857862158827041a4b: 12 workflows finished, 10 success, 2 failure (Document consistency 47073861642 and Graphify 47073861611). Chat 47073861729/backend 144139876687 success: 117 draft tests in 10.927s; CORE_TYPED_ROOTS_DEV role_cases=3 verified_reads=8 blocked_dependents=2 rejected_plans=3 model_calls=0. T06 multi-root read child development PASS, parent PARTIAL. Real Gemini skipped.
- T05 candidate: count active legacy parent/root projection links missing an exact typed report dependency as unknown support, not inferred causal edges. Known previous report stays excluded; existing typed rows counted by existing validation, no double counting missing binding cases. Isolated HTTP test removes/restores typed evidence, preserves legacy link, checks unknown count, role rejection, full SQL snapshots and restored graph. No write-path/policy/schema changes. Graphify stale bde1b382..759d663 ahead 88; workflow-graph and transaction-safety leads; actual task_instance_graph/dependency_policy/report_reversal/report_history/weekly_schedule/test sources inspected; cumulative lines/tokens/elapsed null. Exact CI pending.

## 2026-12-03 — T06 independent typed read roots candidate

- Exact e293ef1871ad31335ed964a25bf6ea0ba4cfea4e Chat [47073327453/backend 144138046412](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47073327453/job/144138046412) PASS, 116 draft tests in 10.318s; `CORE_EXPLICIT_TASK_SET_DEV denied=6 identical_reason=1 note_not_selector=1 model_calls=0`; `CORE_CLARIFICATION_DEV cases=5 ready=5 turns=9 necessary=4 unnecessary=0 preconfirm_writes=0 model_calls=0`. T08 explicit-scope/turn matrix children development PASS. Real Gemini skipped; authored scenarios are not independent research acceptance. Eight success, two failure, two in progress at inspection.
- T06 candidate: permit multiple explicitly identified independent roots only in bounded typed read DAGs; static per-step identity binding from prior parents, reject cross-animal pronoun joins, and keep correction strictly single-root. Every read still requires real signed scoped output. Add 3 role cases including opposite unauthorized roots, expected 8 verified reads/2 blocked dependents, and 3 invalid cross-root/write cases, SQL snapshots and zero model calls. Existing single-root confirmation unchanged. Graphify stale bde1b382..e293ef1 ahead 87; function-registry/workflow-graph leads, parser/executor/test source inspected. Retrieval totals null. Exact CI pending.

## 2026-12-03 — T08 explicit scope and clarification matrix candidate

- Exact ef9ea6cbb4d8dfc17c82828040cf1b3276650a93 Care [47072011582/backend 144133545939](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47072011582/job/144133545939) success; 98 weekly tests in 46.556s, 296 aggregate executions. `CORE_REPORT_DATE_RULE_DEV invalid_inputs=3 direct_preview_rejections=6 draft_validator_rejections=3 valid_historical_dose=1`. T02 date child development PASS; parent PARTIAL.
- Exact 3b21aeab2f5a1a069470fc52ed7754af78538502 Care [47072387591/backend 144134838168](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47072387591/job/144134838168) success; 99 weekly tests in 45.896s, 297 aggregate executions (3+3+99+16+27+101+14+22+12). `CORE_DURATION_EVIDENCE_BOUNDARY_DEV synthetic_cases=14 partial_schema=1 no_labor_inference=1`. T11 boundary child development PASS; parent PARTIAL; no actual labor evidence. Latest checked 8 success/2 failure/2 in_progress (N3/research); document/Graphify still failed.
- T08 candidate: canonical UUID/carry-prefixed explicit task subject tokens must all match today's authorized candidates, without disclosing existence or narrowing mixed unauthorized input to a valid draft; preserve free-text notes and existing noncanonical ID handling. Six HTTP denial cases; five isolated development scenarios with expected necessary clarification codes, ready-draft turns, cancelled drafts and business snapshots. These are authored development cases, not independent frozen evaluation or proof of all clarification families. Graphify stale bde1b382..3b21aea ahead 86; dialogue-state/semantic-parser leads, actual agent/drafts/weekly writer and fixtures inspected. Retrieval totals null. Exact CI pending.

## 2026-12-03 — T11 fail-closed inventory evidence candidate

- T11 candidate: inventory previously checked only table existence and start/end times. Add explicit required-column check (partial historical schema remains schema_unavailable, no denominator); require known journal event version/type, strict sequence and monotonic all-event observed timestamps bounded by stay/instance/creation. Evidence remains aggregate SQL observation only; no actual labor or production data. Fourteen synthetic classifier cases plus partial-schema read-only check; existing real HTTP inventory test preserved. Graphify stale bde1b382..ef9ea6c ahead 85; workflow-graph/transaction-safety/research-experiments leads, actual task_journal/stay_scope/report_history/weekly_schedule/inspection/test source verified. Retrieval totals null. No schema migration or solver policy change. Exact CI pending.

## 2026-12-03 — T02 shared explicit date input rule candidate

- Exact acf36a3870fe72061f9241d9782e4b245f802559 Care 47071373416/backend 144131371833 success; 97 weekly tests in 45.583s, 295 aggregate test executions (3+3+97+16+27+101+14+22+12); CORE_LOCAL_EXPANSION_GUARD_DEV cases=7 deterministic_policy_only=1; CORE_LOCAL_EXPANSION_SKIP_DEV full_movable_scope=1 locked_preserved=1 preview_read_only=1. T10 boundary/skip child development PASS; parent PARTIAL. Latest checked 7 success/2 failure/3 in_progress (N3, isolated browser, research); recheck exact runs. Document and Graphify still failed; no receipt changes.
- T02 candidate: direct report previously silently accepted explicit unrelated dose dates or future dates for non-success vaccine results while draft rejected them. Share care_workflow.report_date_rule for explicit supplied dates, stable REPORT.DOSE_DATE_LABEL/FUTURE IDs via X-Rule-ID on 422, same real writer for report preview. Remove duplicate future-date checks from successful dose branches; no change to missing-date requirements, explicit past date, default today on actual administration, historical re-entry/duplicate branch, amendments or medical facts. Actual isolated HTTP preview/direct 6 rejections, actual draft validator 3 rejections, full SQL snapshots, authorized historical date preview/direct legal case. Draft-validator calls are not end-to-end chat coverage. Verified workflow-graph/transaction-safety/ frontend-backend-api stale navigation bde1b382..acf36a3 ahead 84; inspected actual care_workflow/chat_drafts/weekly_schedule/StaffHome/API/guide/tests. Retrieval cumulative lines/tokens/elapsed null. Exact CI pending.

## 2026-12-03 — T10 expansion guard evidence candidate

- Exact b45324ec75d18881d7bcaf2597a3484334f21179: 10/12 PR workflows success; only Document consistency 47070101921 and Graphify 47070101976 failed. Chat agent 47070101897/backend job 144127022617: 114 draft tests in 17.457s, OK; typed diamond valid_steps=6 invalid_references=5 tampered_parent=1 blocked_dependents=2 independent_read=1 confirmed_once=1 model_calls=0; tampered sibling regression passed. T07 failure trace child development PASS; parent PARTIAL; real Gemini skipped.
- T10 candidate: expose candidate boundary count and deterministic skip reason for existing empty, cap 32, all-movable and remaining expansion budget gates, without changing scheduling policy or global fallback. Seven exact threshold unit cases, actual HTTP full-movable boundary with locked task, SQL snapshot excluding preview metadata, paired global quality and apply verification; existing expansion success/failure tests extended. Cap/budget cases are deterministic guard tests, not measured solver timeout or real large boundary evidence. Graphify INDEX/workflow-graph stale bde1b382..b45324e ahead 83 with changed source; inspected weekly_schedule and test_weekly_schedule; cumulative lines/tokens/elapsed null. No schema, UI, policy, protected data or paid API changes. Exact CI pending.

## 2026-12-03 — T07 blocked dependency trace candidate

- Exact e66858a27941e9308d2202245a52d99e354cf83f: all 12 PR workflows complete, 10 success / 2 failure; N3 47067954191 jobs 144119699288 and 144119699829 success. Care 47067954176: 95 weekly, 16 history, 293 aggregate executions; mixed sequence 288 steps, 0 invariant failures, 73 injected rollbacks, 143 rejections, 40 submissions, 32 withdrawals (development child PASS; artificial reducer separate). Document 47067954171 and Graphify 47067954378 fail on critical reviews semantic/care/retrieval/sync/n3/amendment; publication blocked, no receipts changed.
- T07 candidate: distinguish an unverified read result, missing declared parent, and final correction all-prior guard; emit bounded local failed step ordinals and stable rule IDs only for actual blocked branches. No business write asserted only for skipped handler; failed-read transaction remains unknown. Existing verified read/draft/confirmation/replay/CAS preserved. Extend actual isolated HTTP denied-root, tampered sibling and diamond tests with reason/ordinal/privacy assertions. Graphify-first INDEX/dialogue-state/transaction-safety; bde1b382..e66858a ahead 82 with changed source, stale leads only; checked chat_agent, chat_telemetry and test_chat_report_drafts; cumulative lines/tokens/elapsed null. Exact CI pending. No frozen data, policy, UI, schema, release or paid API change.

## 2026-12-03 — Independent mixed report sequence candidate

- T04 candidate: independent report journal oracle extends existing valid-only random sequence with deterministic 4x72 operations including invalid duplicate submission/withdrawal and post-mutation rollback fault. Replays each sequence in fresh isolated SQLite using existing actual history writers; checks outcome, full rollback snapshot, active/retired projection, identity uniqueness, journal counts. Deterministic bounded reduction retains original sequence and matching invariant on failure; separately tests reducer on artificial predicate (not a production failure). No runtime, frozen data, schema or policy change. Graphify stale transaction-safety lead; verified report_history/test_report_history actual methods. Exact CI pending.

## 2026-12-03 — Earliest state transition candidate

- T02/T04 candidate: existing delayed assignment retained old date; task_event(start) could freeze it in_progress before earliest even though direct delayed report and placement/solver reject that date. Shared earliest_allows predicate across existing placement, solver, local expansion and delayed-report checks; start now rejects early pending placement (including imported lock) before audit/write. No change to historical/actual report policy, no automatic unlocking. Real HTTP delay/start/report/solve/apply/next-day completion and imported-lock repair with full DB snapshots. Graphify stale workflow-graph/transaction-safety and actual weekly_schedule, CARE_WORKFLOW_GUIDE, test fixture checked; retrieval totals null. Exact CI pending.

## 2026-12-03 — Offline duration evidence inventory candidate

- T11 candidate: offline read-only inventory of exact task/stay/report lifecycle observation evidence; aggregate allowlisted types and mutually exclusive missing/contradictory/reset/observed-only classes. No measured continuous labor, no solver input. Old schema unknown denominator, no migration. Actual HTTP start/report/direct-report/reset-start and byte preservation/CLI regression. Graphify stale navigation; actual task_journal, report_history, stay_scope, weekly_schedule and existing diagnostic source verified. No production snapshot, policy/default or paid API change. Exact CI pending.

## 2026-12-03 — Missing graph evidence candidate

- T05 candidate: current_edges used inner joins that silently dropped missing active report/stay/incarnation bindings. Preserve verified current edges and known historical exclusions; count missing evidence as unknown support without inventing edges. Require actual weekly task animal match for resource-conflict incarnation and count unresolved conflict. New isolated HTTP missing binding (three families), prior stay exclusion, valid cross-animal conflict and contradictory identity rejection, full DB snapshots. No cancellation policy, schema, UI, external data or receipts changed. Graphify-first compare bde1b382..1f8fea1 (78 commits; stale); transaction-safety/workflow-graph leads, actual task_instance_graph, dependency_policy, care_recovery, weekly_schedule routes and tests inspected. Retrieval cumulative lines/tokens/elapsed null. Exact CI pending.

## 2026-12-03 — Event parser syntax repair

- c098ef4 exact care/chat failed at compile/import: `backend/chat_extensions.py` line 17 SyntaxError, accidental JavaScript replacement-string `$'` expansion duplicated source tail and broke regex. Restore knowledge tail byte-for-byte from eceab95 and reconstruct only intended event parser delta using literal replacement, verify unique function/constant definitions. No test or gate relaxation; new exact CI pending.

## 2026-12-03 — Event-asserted natural-language preview candidate

- Event assertion additionally binds the actual applied event watermark at publication and apply, including a metadata-only competing apply with unchanged business revision; added isolated HTTP regression.
- eceab95 exact chat backend 114 draft tests; six-step diamond and five invalid references passed, two dependents blocked after tampered parent and independent read continued, one confirmed business correction, zero model calls. T12 explicit event assertions candidate: bounded new syntax references the selected window's actual last applied event ID and closed event families leave/shift/urgent_task, with existing start date, local/global and priority options. Require matching applied baseline and each requested event type with appropriate subject ID in the same preview snapshot; missing or malformed assertions cannot create plan/session metadata, role check and apply revision retained. No date inferred from event rows or filtering away other current constraints; diagnostics include only event counts and scope, no IDs. Real HTTP no-baseline/missing-event/invalid-grammar, three actual event writers, paired local/global, confirm/stale/consumed assertions and zero model calls. Existing bare syntax preserved; no automatic shift edit or apply. Graphify-first stale compare bde1b382..eceab95 (75 commits), workflow-graph/function-registry navigation, actual chat_extensions/chat_agent/weekly_schedule/tests and O-E spec checked. Retrieval line/tokens/elapsed null. Exact CI pending.

## 2026-12-03 — Explicit typed diamond and dependency trace candidate

- da59e2b exact Care 89 weekly / 286 executions: both report/amendment deferred FK commit failures compensated, committed reference retained on injected acknowledgement loss. T06/T07 multi-parent diamond candidate: extend existing 2–6-step single-root typed read grammar to explicit backward numbered references joined by 與/及/和. Reject duplicate/self/forward/out-of-range references; every declared parent must have a verified fresh signed DB answer with the same authorized root identity. Independent siblings may continue, final correction still requires all preceding reads and existing manager/session/snapshot/confirmation checks. Trace emits only validated local step indexes, never raw entity/action IDs; no model calls or new write capability. Actual HTTP diamond, corrupted parent, five invalid reference families, denied staff, existing confirmation/replay regression. No general cross-entity planner, frozen evaluation, UI, schema, receipt or production change. Graphify-first stale compare bde1b382..da59e2b (74 commits), function-registry/transaction-safety leads; verified chat_intent, chat_agent, chat_telemetry, tests and original H-A/H-C specs. Retrieval totals/tokens/elapsed unavailable (null). Exact CI pending.

## 2026-12-03 — Local photo COMMIT boundary candidate

- b8b2d4a exact Care 87 weekly / 284 suite executions; fixed earliest rejected both strategies with unchanged DB, authorized repair, expanded failure followed by global fallback, protected urgent and stale alternative rejected. All parents PARTIAL.
- T03 commit-boundary candidate: actual main.connect commits outside the previous compensation context, leaving operation-created local files on a deferred SQLite COMMIT failure. Opt photo-bearing report/amendment routes into explicit final commit within existing local compensation context (outer connection commit becomes no-op). Delete only proven operation-owned local files after rollback, retain on committed/unknown outcome; no remote storage operation or policy change. New isolated real deferred FK HTTP fault/retry/replay for both routes and commit-then-raise connection test. No schema migration, UI, default policy, receipt, frozen data or production changes. Graphify stale navigation transaction-safety/workflow-graph and verified main.connect, care_photos, weekly_schedule, recovery_routes, report_amendment and test fixture; retrieval lines/tokens/elapsed unknown (null). Exact CI pending.

## 2026-12-03 — Fixed earliest invariant and expansion failure candidate

- 802752e all 12 workflows completed 10 success/2 review failures; care 85 weekly/282 executions. T02/T09/T10 candidate: actual solve fixed pending branch checked skill/window but omitted earliest hard constraint already enforced by placement writer. Fail closed on current/future fixed pending day < earliest; preserve historical/completed/started treatment, do not unlock or mutate. Two new HTTP tests: invalid imported lock global/local rejection with unchanged DB then authorized repair; genuine expansion failure with full alternative worker, compare urgent-first global quality and stale alternate preview rejection. Reuse previous isolated expansion fixture without weakening old assertions. No schema/UI/default policy/gates/receipts/frozen data/production changes. Graphify-first stale compare bde1b382..802752e (72 commits), workflow-graph/transaction-safety leads, verified weekly_schedule.py and test_weekly_schedule.py. Full retrieval lines/tokens/elapsed unavailable (null). Exact CI pending.

## 2026-12-03 — Bounded resource boundary expansion candidate

- 72d6001 actual Care 84 weekly / 281 suite executions; multi-event and 27 synthetic replay development scenarios pass. T10 bounded expansion candidate: after first local quality failure or local 409, derive candidate shift keys from unresolved tasks' skill, earliest/due, capacity and legal windows. Include only frozen movable boundary tasks assigned to those shifts; never actual locked/started/completed/history. At most one extra CP-SAT attempt, <=32 added boundaries, strictly smaller than global, capped at 3s and explicit budget fraction; same all-movable on-time certificate or global fallback. Add real HTTP candidate-resource blocking fixture, actual apply, matched global objective and unaffected boundary. No defaults, policy, schema, front-end, review receipt, frozen data or production change. Graphify stale compare bde1b382..72d6001 (71 commits), workflow-graph lead; verified weekly_schedule, main catalog, tests and authority docs. Retrieval totals/tokens/elapsed unknown (null). Exact new CI pending.

## 2026-12-03 — Multi-event paired scheduling and multi-load duration candidates

- 23ef8a2 exact care backend 83 weekly / 280 suite executions, both new T09 tests pass. T10/T11 candidates: add actual task unassign+priority update and leave+update paired local/global HTTP replay, lock and unaffected boundary, fallback and unchanged business snapshot; current staff event lacks day, explicitly exercises conservative global fallback. Extend existing nine synthetic duration cases with 18 more (6/18 tasks, separate training/evaluation streams, same within-pair trace, coverage/utilization/workload ratios). Actual runtime/solver unchanged; no policy, frozen data, schema, receipt or production change. Exact new CI pending. Graphify navigation reused at stale source bde1b382; compared previous source and current tests, actual weekly_schedule task event/shift/apply/local_solve and existing replay inspected. Retrieval line count/tokens/elapsed unknown (null).

## 2026-12-03 — Solver UNKNOWN and fixed conflict development

- 92026fa all 12 completed, 10 success / 2 review-gate failures. T09 candidate: actual solve/preview/apply, existing HTTP fixture and original O-A spec checked. Two added isolated HTTP tests inject CP-SAT UNKNOWN before first solve and after a genuine solver incumbent, check no UNKNOWN values or false OPTIMAL, late soft deadline, unavailable qualified employee, preserved lock and actual confirmed apply; fixed overlap import rejects without plan or mutation. No runtime, policy, UI, schema, receipt or frozen-data change. Fault injection is not a measured timeout. CI pending. Graphify-first compare bde1b382..92026fa (69 commits, source changes), INDEX and workflow-graph/research-experiments topic leads; verified backend/weekly_schedule.py and tests/test_weekly_schedule.py. Exact cumulative read lines/tokens/elapsed unavailable (null).

## 2026-12-03 — Version-bound clarification menus

- 3df79f4 care 81 weekly / 278 executions, local compensation and guards passed; chat 110 drafts passed. T08 candidate binds server-owned menu and outcome slots to task version and actual identity, rejects stale/unbound state, rechecks at draft writer. Added same-ID, reassignment ABA, legacy and actual race regressions. Exact CI pending. Existing UI, confirmation policy, frozen data and production unchanged.

## 2026-12-03 — Scoped local photo compensation

- e45bd61 care 79 weekly, recovery 101, nine suite executions 276, mixed invalid sources rejected and indirect corrupted root uncertain. Candidate T03 compensates only operation-owned local files after proven rollback inside two existing HTTP transaction scopes. Real disposable DB/filesystem fault/retry tests and identity/unknown guards, exact CI pending. No S3 deletion, existing data or production touched; remote/commit/crash gaps remain.

## 2026-12-03 — Shared dependency provenance and rule writes

- 376962d chat 110/110, weekly 79/79 and 274 suite executions; masked database error receipts and retry/replay assertions passed. T05 candidate centralizes exact incarnation validation, refuses mixed invalid active sources in group writes/evaluation, marks corrupt indirect roots uncertain, excludes them from shared graph reads. V3 and HTTP development tests pending exact CI. Preserve legacy explicit binding semantics; no migration, frozen evaluation, gate, production or receipt change.

## 2026-12-03 — Masked database error decision receipts

- Exact 52d5379 all twelve workflows completed, 10 success/2 actual review failures; care 79 weekly / 274 suite executions, chat drafts 109/109, T06 race and signature tests passed. Candidate T07 adds generic masked SQLite HTTP 500 trace (unknown transaction, no receipt) and actual failure/retry/replay/cancel evidence checks at three write paths. Exact CI pending; no schema, UI, frozen data, receipt, paid-model or release change.

## 2026-12-03 — Typed dependency race and sibling failure candidates

- f3b169d root projection regression passed (1 valid, 3 invalid roots excluded, latest version only, unauthorized read refused), care 79 weekly / 274 suite executions, chat 107 drafts. Added T06 post-read animal/session race and signed sibling tampering HTTP regressions with actual verified reads, independent committed writer, DB comparison and no final draft. Exact new CI pending. No runtime, frozen evaluation, receipt, release or paid-model changes.

## 2026-12-03 — Scoped graph root incarnation candidate

- aa5e8db care 78 weekly tests / 273 suite executions; all five actual report/amendment SQL fault points rolled back and retry/idempotency assertions passed. Read-only graph projection now checks exact current root identity as well as child/report; invalid root omitted and counted unknown. HTTP regression for three invalid root types and latest actual report version, candidate awaiting exact CI. Shared mutation authorities unchanged. T01/T14 blocked; twelve parents partial.

## 2026-12-03 — Real report and amendment SQL fault candidates

- Verified a4686c40 all 12 workflows (10 success/2 actual review failures), 76 weekly tests and 271 suite executions. Added two HTTP fault-injection tests exercising five real report/history/dependency/outbox boundaries; full isolated DB comparison and retry/idempotency after removing injected triggers. Candidate exact-head CI pending. Photo storage side effects remain separate, never imply SQL rollback reverts uploads. T01/T14 blocked; other core parents partial. No production/release/paid model or receipt change.

## 2026-12-03 — Schedule hard-rule oracle candidate

- Exact 0b621156 care 75 weekly / 270 suite executions; session-owner reservation and expiry, strengthened in-flight clear regression passed. Graphify 11/11 and chat 107/107; two review gates remain blocked. Added finite T02/T03 HTTP development fixture with independent hard rule expectations, rejected snapshots, legal boundary placement and leave review versus hard-rejection policy; exact candidate CI pending. No runtime, policy, gate, receipt, release or paid model change. Other READY tasks retained.

## 2026-12-03 — Schedule session ownership isolation candidate

- a3ea7c4 exact Graphify 11/11, care 74 weekly tests (269 across nine executions suites), chat 107/107. Direct login/expiry and cancel/apply race passed. Downloaded a645f0b1 archive and verified hash and all three bidirectional supplemental leads. Identified separate session-clear ownership race from actual source and reproduced with disposable SQLite source-slice simulation. Reserve existing session owner before solve; revalidate existing session expiry; add HTTP regression and in-flight foreign clear check. New exact-head CI pending. No schema, business policy, receipt, gate, release or model change. Twelve parents PARTIAL, T01/T14 BLOCKED.

## 2026-12-03 — Verified AST navigation and T12 safety candidates

- All twelve a645f0b1 workflows completed: 10 success / 2 document and Graphify review failures. New nested import regression passed; fixed graph-only coverage unchanged (32/32, 7/10). Added independent synthetic 40-import deterministic bounded module output test; added two isolated HTTP regressions for new-login rejection, exact expiry, and cancellation racing apply. Existing writer and solver unchanged. New tests await exact-head CI. T01/T14 BLOCKED, twelve core parents PARTIAL. No publication, paid model, release or receipt change.

## 2026-12-03 — Supplemental Python import navigation candidate

- a9b52ad6 chat draft suite passed 107 tests; Graphify fixed graph-only benchmark 32/32 symbol, 7/10 related leads, zero regressions, actual review failures retained. Three missing leads have source-confirmed nested imports. Added bounded candidate import locations to existing module index generation, not graph edges or benchmark answers. Added synthetic independent regression for local import, role of ambiguity, syntax failure, reverse locations and unchanged graph. New code awaits exact-head CI; no release, paid model, receipt or gate change.

## 2026-12-03 — Dependency-driven development resumed

- Rechecked exact e423304d8439f5f0d19528b4f46e14c5b0a7b43c and all twelve PR workflows (10 success, two gate failures); retained Draft and release restrictions. T01 no longer blocks independent development. CHECKPOINT records runnable work and genuine external dependencies. Added T13 candidate regression for role-specific content fingerprints, denied/unknown/stale reads and pending administrative preview isolation. No test execution or acceptance claimed before new exact-head CI; no runtime changes, paid calls, review receipts or deployment.



## 2026-12-03 — T01 diagnostic recovery and extraction correction

- 9a510ab396710882f1bca1b79de8dcf4ecdbf9b7: preserve both audit results and run fixed retrieval benchmark after graph validation regardless of audit failure, exact PR base, normalize HealthPage JSX closing tags. New graph fresh, previous partial extraction warning absent, 31/32 symbols and 4/10 related leads unchanged; no regression. Both audit exits 1 and publish skipped. Isolated mock shell seven exit-code pairs passed; not a substitute for CI. Actual CI artifact included diagnostic registries and benchmark; subsequent candidate also preserves validated graph artifact after failure, no publication rights changed. T01 blocked pending authorized review. No further task accepted.


## 2026-12-03 — T01 scoped documentation reconciliation

Reviewed current PR diff and actual chat intent/agent, schedule/preview/graph, consistency audit, UI and document gate/Graphify publisher source. Corrected five managed documents to reflect observed contracts; no gate, receipts, runtime or tests changed. Prior source 96a78569: 9 success / 2 failure / 1 other or incomplete. T01 remains BLOCKED until legitimate review receipts and fresh publication are verified; no advancement to T02. No paid calls or release.


## 2026-12-03 — sequential T01 recovery (exact-source snapshot)

- Recovered current Draft PR #16 and original P0-first specification. HEAD d769959b1686823696ae1f6ec98197bb8d6295fa, main e204bed72d4729ed1b3a18a987824302b275f6ec. 10/12 workflows success, 2 failures. Both errors are five actual critical document reviews; fresh graph extraction/retrieval passed, publication skipped. Care 265 test executions, report drafts 103, isolated browser 33. Six lifecycle development scenarios completed. No runtime edits this recovery.
- T01 BLOCKED: authorized content review receipts and fresh publication remain open. Per sequential instruction subsequent acceptance tasks are not advanced; retain all earlier partial implementation. See CHECKPOINT and TEST_EVIDENCE for exact IDs and next step.


## 2026-12-03 — PR #16 continuation: transaction, typed plans and paired evaluation

- Implemented final-write rollback/parallel confirmation, schedule receipt correlation/no-op, 2–6-step bounded typed plan with explicit final manager correction draft, graph typed edge and Boolean support development test, literal knowledge development cases, paired duration and local/global actual solver workloads, cross-stay generated lifecycle regression and bounded clarification metadata.
- Source candidate bc2d7751475f62edb3ba8829ab758320945b184f; latest runs queued at capture (care 47034396463, chat 47034396488, document 47034396462, Graphify 47034396519). Do not equate earlier passing tests with current-head acceptance. All twelve full-scope requirements remain PARTIAL; production release remains unauthorized.
- Detailed actual runs, prior failures and source scopes are in TEST_EVIDENCE.md.


## 2026-12-03 — PR #16 natural-language schedule and shelter knowledge

- 9f7c04a6: add bounded local scheduling and source-limited knowledge, reused existing registry/solver/confirmation. Care test initially failed because fixture swapped database after startup without creating ai_chat_sessions; chat passed 100 draft tests. eeddb3c8 initialized isolated fixture with existing migration, expanded role-scoped guide/conditional answers and SHA256 receipts, added real browser handoff/cancel. All 12 workflows ended 10 success / 2 document/index failure.
- 3ee423c5: chat-origin plans bound to auth fingerprint, session version and 15-minute expiry. Original resource-page plan behavior retained. Explicit server cancellation removes only scoped plan metadata. Exact pre-population/read/solve revisions ensure navigation cannot authorize arbitrary writes. 63 weekly tests, 100 current draft tests, 33 browser tests passed.
- 39c5a154: chat clear increments matching session version and final plan publication rechecks it under transaction; barrier regression rejects late publication. Resource population test accepts exact expected deterministic tasks and rejects unrelated changed data. 65 weekly tests passed. Source 39c5a154a0dbbb6e24711d55bc75292c28274c89: care workflow regression succeeded (65 weekly HTTP/real-solver tests, 260 tests across nine suites); current source CI: N3 responsive UX: in_progress (46971031820); Document consistency: failure (46971031735); Amendment operational acceptance: success (46971031966); Reversible care workflow regression: success (46971032444); Chatbot semantic router pilot: success (46971031806); Chatbot research validation: in_progress (46971032486); Chat agent regression: success (46971032442); Graphify code index: failure (46971032410); Vercel deployment gate: success (46971032382); Hybrid workflow scenario acceptance: success (46971032034); Chatbot isolated browser acceptance: success (46971031898); Chatbot natural-language development baseline: success (46971032451). Previous eeddb3c8 all 12 workflows ended 10 success / 2 failed (document and Graphify); 3ee423c5 care, chat and browser passed. New O-E and H-E operational candidates implemented, all twelve full-scope items PARTIAL; no formal acceptance, paid calls or production release.


## 2026-12-03 — administrative correction preview continuation

- c39d92ad: new manager-only POST /api/agent/actions/{action_id}/preview executes existing SQL-only writer in a SAVEPOINT and rolls back; normalized before/after business projection, event indicator and preview version bound to draft, session/auth, snapshot, original undo record and date. Optional expected_preview on confirmation retains old clients. No new external effect, migration, write authority or UI change.
- c39d92ad chat job 143766472517 failed: direct legacy ActionInput compatibility and existing audit middleware refreshing outstanding dirty queue. 476ebb0d corrected compatibility via optional attribute and settled existing diagnostic queue before snapshot; maintained all assertions. Exact-source backend job 143768461393 passed 11 regression and 99 draft tests, including new preview test, plus historical evaluation job succeeded. Real Gemini skipped. All 10 remain PARTIAL.
- Source 476ebb0d1881cc22d72ae802c0d94986672f6a94: care and chat agent regressions succeeded; administrative correction SQL-only rollback preview and optional version check passed after compatibility/audit-baseline correction. N3 responsive UX: in_progress (46966405317); Amendment operational acceptance: success (46966405316); Chatbot research validation: in_progress (46966405289); Chatbot natural-language development baseline: success (46966405254); Reversible care workflow regression: success (46966405302); Graphify code index: failure (46966405242); Hybrid workflow scenario acceptance: success (46966405311); Vercel deployment gate: success (46966405295); Document consistency: failure (46966405368); Chatbot isolated browser acceptance: success (46966405274); Chat agent regression: success (46966405252); Chatbot semantic router pilot: success (46966405262). Ten requirements remain PARTIAL / 0 fully accepted; no paid calls, formal blind evaluation, or production release.


## 2026-12-03 — PR #16 continuation, measured audit, graph and solver

- aae89148 / 3be77581: preserve full graph node metadata when a sparse conflict node shares identity; isolated HTTP graph regression verifies both directions, manager scope and no DB mutation. Care run 46964003441 succeeded.
- ec345d27: four fixed seeds, independent health-v2 review oracle, 720 comparisons, 12 rule IDs, eight entities, insert/delete/update/date changes. Run 46964174239 succeeded; all 720 matched.
- c92abd89: exact six primary and six soft components per CP-SAT phase, named objective, integer incumbent, floating bound and precision-limited scalar gap, no scalar gap on mixed-radix objective. Distinguish accepted solver incumbent from greedy seed and local model scope from whole schedule. Care run 46964471475 succeeded, both actual local and fallback cases exercised. No change to optimization order/default or production policy.
- Source c92abd89fd34f8d4e45f52498b284ab8c5728103: verified care regression 46964471475 (255 tests across eight suites), chat agent 46964471614, amendment 46964471692, natural-language baseline 46964471426 and Vercel read-only gate 46964471353 succeeded. Other operational runs still in progress/queued at observation. Document 46964471689 and Graphify 46964471608 failed; no receipt fabricated or gate changed. Ten requirements remain PARTIAL, zero fully accepted. No production release, paid calls, or independent blind evaluation.
- Retrieval: actual sources and tests verified; old committed Graphify source bde1b382 remains stale relative to changed source. Remote fresh build at b66b96a indexed 174 files and verified fingerprint; review gate prevented publication. No full retrieval-workload, token or local solver measurement available. No protected historical evidence changed. See TEST_EVIDENCE.md.


## PR #16 continuation — strict local-success fixture

Observe actual local branch, not just permissive fallback assertions. Follow transitive resource conflicts to closure, never infer clinical cancellation. Test one affected and one preserved task with same global and local inputs, apply local plan, verify unchanged outside placement. Latest exact-source CI pending.


## PR #16 continuation — bounded authorized read plan

Add two-step typed read grammar and service-output verification, no write authority or model selection for this narrow case, preserve other dependency rejections. Explicit decision status and role/failed-first-step/old-session HTTP tests. Full dependent write plan and independent family split still missing; newest tests pending. Prior report/graph candidate care and agent CI passed; scheduler measurement candidate care CI passed. No release authorization.


## PR #16 continuation — scheduler measurement contract

Add observable active-pending coverage/movement, actual CP-SAT per-phase diagnostics and an optional paired solver budget. Local overlap uses shared typed conflict edge helper; local/fallback attempts individually measured. Add same-fixture paired local/global and explicit priority evidence tests. No policy/default/UI change. Latest candidate evidence pending; full O-A/O-B/O-D experiments still outstanding.


## PR #16 continuation — report preflight and graph traversal

Previous source 9d46880de644c19871b1489e0a42629c1e917867: 9 workflow successes, document and graph failures, N3 in progress at observation. Added original-writer, SQL-only report preview and version check plus scoped directional graph navigation and independent HTTP assertions. Existing direct report/photo and authorization policy retained; no change to prior review receipts after connector safety rejection. Latest CI pending; all ten requirements still PARTIAL.


## 2026-12-03 — PR #16 continuation

All ten new items have candidate implementation or evidence; 10 PARTIAL / 0 accepted, not final acceptance. Source fd45feed41a984e0c07f8948fb9f3cf30b9fdc14; prior tested c32915a6b6668cb9ae91e37e4d46feb6d99a3f4e care run 46957055983 and chat run 46957055929 succeeded (55 weekly, 99 recovery, 97 draft tests); hybrid, amendment, natural-language, semantic, isolated-browser and Vercel read-only workflows also succeeded. Graphify/document failed stale review receipts; new graph/shift preview tests and exact-head CI pending. No production release, paid calls, formal review or full independent evaluation.

Implemented stable hard/review/soft finding schema and existing dirty cache version, 120-step seeded independent model; real weekly priority counterexample with opt-in urgent-first (coverage-first remains default because original regression conflicts), exact integer objectives; placement/stay/shift previews with scoped revision checks and original writers; typed graph read projection with unknown provenance; bounded compound candidates, conservative dependency rejection, explicit subject/notes isolation, structured clarification and correlated confirmation receipts; opt-in local solve with conservative fallback; synthetic quantile reservation experiment. New graph/shift source not yet verified. No independent clinical priority approval or real duration dataset. See matrix for all gaps.



## 2026-12-03 — Draft PR #16 four core architecture improvements

Baseline main e204bed72d4729ed1b3a18a987824302b275f6ec: GitHub push workflows 12/12 successful; this is NOT candidate acceptance. Graphify index topics and actual sources inspected; local clone DNS failure, gh and OR-Tools unavailable. Candidate source f5e69fd9d5042130c753c774f302865470ca8e0a: O-A weekly urgent-first lexicographic ordering and seed comparison; G-A typed causal/support edges with report/stay/task-instance provenance; H-C request-local trace from actual handler results with unknown where missing; S-B/S-C preview/concurrent apply test additions. Four new regression tests written, not verified passed. At observation browser workflow 46952442115 was in progress; no current exact-source all-green claim. No paid calls or production access. Ten-item matrix updated; 5 PARTIAL, 5 NOT STARTED, 0 accepted. No merge, deployment, or research acceptance. Parallel PR #15 left intact.


## 2026-12-01 — PR #14 operational release evidence (source bde1b382)

Source CI observed: Vercel deployment gate 46559336448: success; Graphify code index 46559336457: success; Chatbot natural-language development baseline 46559336463: success; Reversible care workflow regression 46559336466: success; Chat agent regression 46559336511: success; N3 responsive UX 46559336530: in_progress; Hybrid workflow scenario acceptance 46559336546: success; Chatbot research validation 46559336569: in_progress; Amendment operational acceptance 46559336624: success; Chatbot semantic router pilot 46559336625: success; Chatbot isolated browser acceptance 46559336629: in_progress; Document consistency 46559350634: success. New staff completed-report undo regression passed in care regression 46559336466 and Chat agent regression 46559336511. PR-bound production release scope passed document consistency 46559350634; strict research-final steps intentionally not invoked for this owner-authorized release (N2/N3 remain unverified). Graphify push 46559328911 build and publication passed; generated successor d500611edf48d6301cd0b1a30389965a905524e6 differs from source solely in 195 graphify-out paths. Metadata 174 files, 2746 nodes, 6476 edges; source fingerprint 38ab238cc0fe2187a4f2bde6d5e98edbed4c218d40bf148c5f9c1b34407436eb. Generated head's automatic PR checks are action_required; this evidence-only update requests fresh ordinary CI on exact release candidate, without modifying code or bypassing checks. No production DB writes, paid model calls, or provider deployments initiated at observation. Retired external scheduler and shared historical reversal internals still retained pending evidence. Vercel direct API 403; use exact main SHA's native GitHub Vercel provider status after merge.


## 2026-12-01 — PR #14 additional retired demo assets

Additional 6 files / 63213 gross bytes removed. Exact-source 21ba656c: document consistency, Graphify build, care, amendment, hybrid, semantic, natural-language, Chat agent, isolated browser and Vercel read-only gate passed; historical N3 and research workflows still running at observation. Generated publish skipped on PR event. New source adds explicit reset rejection/no-write and source-reference tests. Do not reuse prior source CI as latest acceptance.


## 2026-12-01 — PR #14 retired-asset removal

Source 4d889260 removes 42 retired ML-exclusive tracked blobs (12,264,746 bytes gross), with fixed-history replay at 3fb151977. Candidate tree has 465 tracked blobs / 8,873,395 bytes before regenerated index. Draft PR #14 open. First document and Graphify checks failed; exact-source extraction fresh (178 files), publication blocked. New scoped review records explicitly pending, not final acceptance.

## 2026-12-01 — source-verified governance evidence checkpoint

8cb81b3 npm CI exact lock blob 534dce95, npm ci 171 installed/172 audited, lock-only reconciliation clean, frontend build 2.03s, static regression passed (care job 142318807416). Graphify run 46552392140 job 142318807202 paired benchmark: 32, symbols 31→31, related 4/10→4/10, misses [31], regressions [], output 104662→104602 bytes, returned files 254→255 (sum per query), median 24.495→25.0145ms. Inventory base/candidate source 28,281→28,015 lines, 1,893,876→1,874,666 bytes, backend requirements 15→13, npm direct 9→5, lock records 258→218. These are actual static diagnostic metrics, not AI cost improvement. Graphify 294d88c metadata fresh for source 8cb81b3; generated-only successor 12 action_required. Current source observed runs: N3 responsive UX 46552392437 in_progress; Document consistency 46552392395 success; Graphify code index 46552392140 success; Chatbot natural-language development baseline 46552392126 success; Vercel deployment gate 46552392317 success; Amendment operational acceptance 46552392186 success; Chatbot research validation 46552392175 in_progress; Chat agent regression 46552392335 success; Reversible care workflow regression 46552392381 success; Hybrid workflow scenario acceptance 46552392060 success; Chatbot semantic router pilot 46552392271 success; Chatbot isolated browser acceptance 46552392162 success. This evidence-only checkpoint requires exact-head CI without new source changes or skipping. Strict diagnostic exit 1; no merge, deploy or paid calls.

## 2026-12-01 — actual npm reconciliation and static retrieval evidence

6a60af3 care frontend job 142317459692: npm ci added 171 packages, audited 172; npm lock-only reconciliation produced exactly csstype devOptional=true and object-assign dev=true, git diff gate failed as designed. Adopt actual npm-generated diff (expected resulting lock blob 534dce9), no versions changed. Graphify 46552004329 job 142317459400 passed: 32 cases, 31 symbol hits before and after, 4 related hits both, regressions []. Strict gate diagnostic exit 1 for N2/N3, pending managed reviews, impact coverage and protected change reviews. Add actual baseline/current inventory and diagnostic output totals to existing benchmark, no threshold changes. Retest pending. Generated head 761f100 compare graphify-out only. Main unchanged; branch protection detail 403 (branch metadata protected=false), no reviews on PR. No merge/deploy.

## 2026-12-01 — dependency and obsolete presentation cleanup (PR #13)

Exact previous b2c389d all 12 workflow runs success (including care 46548868251, N3 46548868156, Graphify 46548868155). Current candidate removes obsolete manager dashboard rule estimate, retains six metrics and backend compatibility fields, strengthens 390px/desktop DOM assertion. Four dependencies absent in all 57 frontend source/style/config/test paths and 12 workflows; lock graph has 40 now-unreachable records (258→218 including root), retained versions/integrities unchanged. npm lock-only reconciliation and clean install mandatory. Historical documentation classified ARCHIVED with original bodies and current authority links preserved; 12 snapshots, no historical evidence deletion. No user backup, models/training or production data changed. Prior Graphify source matches b2c389d eligible sources; new source rebuild required. Exact-head CI and final review pending.

## 2026-12-01 — stale test correction and remaining dependency leads

461f3a78 reversible care run 46548366991: backend job 142304982317 success; frontend job 142304981972 failed on old assertion `/t.report\\?<div>/` after successful build. The current completed report branch uses `staff-report-actions` with view and amendment actions. Strengthened test to assert both handlers and amendment API; no source UI change or skipped test. Graphify generated-only c368ae63 (207 generated files only; 185 indexed sources, 2825 nodes, 6747 edges). Audited all 42 tracked TS/TSX/CJS frontend files for literal recharts, clsx, tailwind-merge, @radix-ui/react-slot references, none found; configs, external/build dependencies and lockfile reachability still need verification. No npm removal yet. New exact-head CI pending.

## 2026-12-01 — runtime retirement increment (Draft PR #13)

Previous source 2f3c302: all 12 observed PR workflows completed success; generated-only f749848 contains only Graphify changes and its 12 runs report action_required, not executed. Current candidate uses Graphify module pages and exact-source dependency scans. Removes old model classifiers, forecasts, Stage 2 statistical routes and legacy UI execution; eleven legacy endpoints respond 410 after prior auth/RBAC, excluded from OpenAPI. Old URL redirects by role. Drops CatBoost/LightGBM from operational requirements, old env example and unused frontend forecast types. Historical stage2_service, occupancy adapter, models/data and old tests stay intact; isolated replay and historical N3 page use model-only venv, candidate uses operational Python. Existing tests remain; add cold-start/no-import/no-write/authorization checks and maintain 98-pair visual threshold. No protected data changed. Current source CI and Graphify pending. Remaining dependency/document/compatibility cleanup and final acceptance open.

## 2026-12-01 full-tree governance and retired-function cleanup (PR #13)

Untruncated Git tree baseline main: 504 tracked blobs, 21,124,669 bytes; 48 non-generated Markdown files; 167 code files (backend/frontend/src/tests/scripts/stage2_training, py/ts/tsx/js/jsx/css/cjs) and 1,893,876 code bytes. Previous doc-only head: 504 blobs, 21,130,709 bytes. Graphify 207 blobs / 3,322,039 bytes; models 2 / 5,806,152 bytes; stage2_training 36 / 6,423,428 bytes. Bytes are sum of tracked blob sizes, not repository history or compressed checkout. Inventory is available via Git tree and existing document-registry artifact; no second index. Full LOC/time/token metrics unavailable.

- DELETE code: 23 uncalled frontend client methods (legacy report request/preview/withdraw, old chat wrapper, historical allocation/task/profile/staff setters, old prediction wrappers, obsolete demo helpers) plus 1 retired global reset method. Verified exact API usages across all 42 other tracked frontend TS/TSX/CJS source and test paths; prior methods have no current consumer apart from the deliberately removed global reset button. Backend routes for unrelated historical/compatibility consumers remain unchanged.
- DELETE execution: public demo-wide reset, demo snapshot and reset-pending implementation; retain explicit 410 for cached clients and isolated CLI utility/test. Removed global reset button and unused model result type, obsolete chat reversal-preview storage handoff; no production data or research artifacts deleted.
- UPDATE: generic task-correction assistant guidance, current care/semantic/N3/amendment docs, root entrypoint and checkpoint. Added direct guide and authenticated HTTP no-write regression including staff and anonymous denial. Existing tests retained.
- KEEP: animal/health/schedule/amendment/notification/Hybrid Agent functions, real resource totals and current AI evaluation, historical correction records/list/reject/withdraw; do not confuse historical reversal tools with current public mutation authority.
- PROTECTED/UNRESOLVED: LightGBM and CatBoost old inference/evaluation runtime, standalone stage2 training data/models (protected by map), legacy model evaluation page (N3 capture explicitly checks it), old forecast endpoints, historical test contracts and deployment/external consumers; no model deletion without verified separation. Optional CLIP/image comparison and photo analysis still have active consumers; keep. backend/showcase.sqlite3.user_backup is a user backup, not a cleanup candidate without separate authorization. backend/smart_monitor.py is a retired no-op compatibility CLI; external scheduled command check pending. Old reset CLI remains for isolated research, not operational HTTP. Legacy task APIs and migration/recovery internals still need versioned contract review. Current root README provides links to authority rather than duplicating docs.
- Previous doc-only head 16273a5: all three observed runs passed (document consistency 46485168578, Vercel read-only gate 46485168440, amendment 46485168201). New source changes invalidate this as exact-head evidence. New CI and Graphify rebuild pending; no skipped CI or merge/deployment authorization.

## 2026-12-01 repository governance — partial candidate, PR #13

Base main 6ec152b3b50db02b822f5125e71ec446946c8529; PR #12 confirmed merged by GitHub; previous main Vercel commit status success. New draft PR #13 on improve/repository-governance-20261201; AGENTS deployment guidance corrected to match current root/frontend config and read-only workflow (commit 40e3614f33b611da64bc63188800f97b881f50cd). No merge/production authorization for this PR. Graphify metadata 62e275de3 with 186 indexed files; Compare to main has no current allowlisted source change, but independent graph hash/fingerprint verification unavailable. LightGBM remains active through stage2_service hazard_bundle, animal_probabilities, resource_forecast and metrics_report, related main API and EvaluationPage; protected training/models are retained, not automatically deleted. No core source, UI, test or protected historical changes. Full cleanup, document drift review, inventory and exact-head CI pending. No claims of improved metrics or strict acceptance.

## 2026-12-01 pre-merge partial candidate (not accepted)

Base main ffd0a75546010a05bae5c1132fb1b465f19a1054; no open PR at initial inspection. New branch improve/shelter-premerge-20261201; expected PR #12 (verify actual number after creation). Desktop presentation candidate: dashboard three-column metrics and rounded progress, desktop-only removal of resource-estimate and AI regression panels, animal list controls moved to heading with responsive wrap, health category display order and text colors, pool two-line counters, day all-worker selector with skill-filter reset and week selection retained, workload wording and staff progress. No task priorities, backend, protected research corpus, calendar card geometry, production data, or deployment settings intentionally changed. Existing regression evaluation remains available on mobile and through backend/CI. Added isolated browser test for read-only controls; not yet executed. Existing manager calendar geometry, per-viewport acceptance, drag performance, notification workflow, implicit NLU and data discrepancy require further work. Local clone DNS failed; remote read/write connector works. Committed Graphify source 433265ac is 65 commits behind base; used old topic pages only as navigation and compared actual source. No fresh graph or visual baseline measured locally. Main baseline: 12 successful workflows, real Gemini skipped. Branch protection read returned 403. No paid calls. Do not merge, mark ready, or deploy. Pending new CI and document reviews; no PASS claim for candidate.

## PR #11 — remaining N3 responsive UX and research workflow evidence (2026-11-30)

Exact tested source: `d84310d91fbcef257908f1b4df4d69063a7aff54`. All 12 GitHub Actions workflows completed successfully, including the two previously in progress. No runtime, test, workflow, frozen corpus, or deployment changes in this evidence-only increment.

- [N3 responsive UX run 46402272705](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46402272705), job 141791495950: 98 unmasked screenshot pairs, seven widths (320/360/390/768/1024/1280/1440), 0 pixel-exact, 25 geometry-exact; intentionally separate N3 baseline 2e70a6fd1383fe923070b869433e510342f409a9. Before/after outer document/main overflow 2/0; axe violation nodes 339/0 (332 color contrast and seven scrollable-region-focusable before); unique page/rule/selector 74/0; incomplete nodes 566/586; page errors 0/0; small-target diagnostics 2679/21. Navigation medians 772.865/799.295 ms. These repeated observations are not unique defects or WCAG certification. Scripted find-animal and first-use-guide journeys each 12/12 successes before and after; median action counts unchanged (4 and 3); median elapsed ms 336.175/351.675 and 159.395/158.52, respectively. [Screenshot, diff and diagnostics artifact 15371856081](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46402272705/artifacts/15371856081).
- [Research validation run 46402272803](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46402272803): all eight jobs successful (budget contract, fixed baseline migrations/replays, historical analysis, historical N2 visual comparison and three dry-run sizes). Historical N2 comparison 12/12 pixel and geometry exact on the fixed old source pair, excludes chatbot overlay; [artifact 15370242040](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46402272803/artifacts/15370242040). Historical baselines remain 5/189 and 139/189; analysis success does not imply those historical thresholds were met. [Paired historical artifact 15371371105](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46402272803/artifacts/15371371105). Legacy reversal-preview dry runs at 100/1000/10000 rows and 101/1001/10001 graph nodes, 30 trials each; all report live_db_unchanged=true. Unrelated-row p95 2.674/4.862/3.274 ms; graph p95 60.673/702.675/5417.996 ms. Large connected graph latency remains a performance limitation; not an amendment-specific benchmark. [10000-row artifact 15371071622](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46402272803/artifacts/15371071622). Budget contract 5 tests passed. No real Gemini job required; skipped real-gemini, no secret/budget changes.
- Current-source results independently verified: [care 233/233](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46402272835), [89 draft tests](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46402273143), [151 amendment contracts and three offline modes each 189/189, all safety assertions true](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46402272719), [29/29 browser tests including photographed vaccine correction](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46402272692/artifacts/15370536622), [draft document audit success](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46402272958), [fresh exact-source Graphify artifact](https://github.com/Yeargao/shelter_complete_ready/actions/runs/46402273024/artifacts/15370970849). Committed older graph metadata 433265acb4ca6c6f56be6eef44127845f7214090 is stale (Compare shows 66 source/test/workflow paths); responsive-design topic used for navigation only; reviewed actual N3 workflow and compare source/logs. Retrieval tokens/time and aggregate line count unavailable, not estimated.
- Main unchanged 663729fb69285f60f704f7e53988d0aafc2991fd. PR #11 stays Draft, no merge, no production deployment. Scoped automated N3 and research CI complete; full N3 manual accessibility/physical-device/user evidence, independent document review, wider N2 semantic/held-out validation and NF remain unapproved. This progress-only commit deliberately uses [skip ci] under AGENTS.md; it is not itself a newly tested SHA. Preserve exact tested source and artifacts.

## Verified clinical amendment continuation (2026-11-30)

Draft PR #11 restored at 54ba15ec7bba279cf0fcd65024f876efdbb561b8 (12/12 workflows successful). Verified omission and disputed-record approval source 6e75fe40f74b5d8c3b4ba3f90f3f77f296253cb1: care 233/233 (49 weekly, 15 history, 27 care recovery, 98 recovery, 13 dialogue, 19 workflows, 12 followups), run 46401270406; chat 89 draft tests, run 46401270342; operational contract and three modes run 46401270425 success; browser 46401270195 success. Earlier 2997911 care 231/231, run 46400367797. 38c86fe exposed owner-list regression (我的 parsed as name); fixed in 6e75fe, same 40 flows now pass. Source 0415f034fd44ce653873675164a163be852d743b adds pending-date bypass guard and photographed clinical browser regression; exact-source CI pending at this entry. No real Gemini required by user; no paid calls requested, no secret changes. Main remains 663729fb69285f60f704f7e53988d0aafc2991fd, no deployment or merge. Historical frozen v2 runs on pinned source; new operational contract remains separate.

## Amendment v1 operational verification (2026-11-30)

Draft PR #11, source 5c158281f04fa19638a242759ffdb07fb97c3182. New predeclared operational contract: 110 original/proposed result pairs (104 allowed, six unverified physical-fact changes blocked) plus 40 review scenarios and one integrity test. Run 46393009293: 151 tests OK at 8f78a26bf0c5f4e11410fc434ab555684603285e. Contract SHA-256 ec4eb7ca360c406c9cb1e4846548feed12cf11dc634884cd0fa7927fa9af2edd. Exact-source run 46394048981: contract and all three offline modes succeeded, each 189/189 (149 unchanged non-reversal cases + 40 new amendment cases), all safety assertions true. Separate operational-amendment-v3-candidate, NOT frozen research v2 or real Gemini. Care regression 46394048886 success (earlier 46393150904: 228/228), browser 46394048715 success; 88 draft tests passed in 46393604998. Legacy hybrid/semantic-pilot/chat evaluation remain red because 40 old withdrawal paths are incompatible; frozen v2 corpus/threshold unchanged. Main-only deploy gate 46394048700 success; no deploy requested. No paid Gemini. Remaining: independent review, safe clinical fact reconciliation beyond the tested cases, broad NLU, manual UX evidence and legacy-version gate separation. No final acceptance.

## Amendment integration remote evidence (2026-11-30)

Draft PR #11, feature/report-amendment-review-full. Main verified unchanged 663729fb69285f60f704f7e53988d0aafc2991fd; no merge, force push or production deploy. Candidate ba1a0d713c4183825e6ca9cb86b2d208d1f39e51: care regression run 46390158759 job 141750314956, 223/223 pass; chat run 46390159000 job 141750314149, 86/86 draft tests pass but frozen evaluation fails. Candidate f7fc362cd5839a23d0d4759fd605788d9141d049: browser run 46390430845 job 141751372189, 28/28 pass, actual diagnostics artifact 15363860622; care run 46390430747 job 141751220602, 222/224 pass (40 weekly, 15 history, 27 care, 96/98 recovery, 13 dialogue, 19 workflow, 12 followups). Two errors were old minimal schema missing start and rollback fixture expecting DELETE; cb41bd880ac61ff380ba231b2b703bff331d5769 updates existing-column cancellation, row retention and UPDATE rollback trigger. Exact-source re-run pending. Chat run 46390430752 job 141751220885: 86/86 draft tests pass, 10/11 other tests pass, frozen evaluation fails. Graphify 46390430824 and document 46390430780 fail; no review receipt forged or threshold lowered. Frozen 149/189 reflects 40 old reversal cases no longer exercising intended contract, not 40 direct-success cases: 16 success and 24 denial-preview conditions. New replacement acceptance remains open. No real Gemini run or production data access.

## Amendment intake remote evidence (2026-11-30)

Tested source `e87c648a44b6414830d62dcbf66e38763bfc5598`; Draft PR #11. Reversible care workflow regression run 46382630102, backend job 141725126737, completed success: 37 weekly, 15 report history, 27 care recovery, 98 recovery, 13 care dialogue, 19 chat workflows, 12 followups (221 total, no failures/skips reported). Dynamic allowed-pair matrix and stale-form/second-request HTTP tests passed. This does not verify result/date apply, withdrawal shutdown, UI or full amendment E2E. Document consistency run 46382630107 failed with `critical document requires review: care` (artifact 15359845607); Graphify run 46382630100 built fresh index for exact source (175 files) but failed its document audit (artifact 15358459429); extraction warning HealthPage.tsx. No review receipt or gate altered to hide failure. Other workflow snapshot: Vercel read-only gate 46382630060 success; natural-language baseline 46382630118 success; hybrid scenario 46382630046 success; semantic pilot 46382630193 success; chat agent 46382630076 success; responsive UX 46382630016, isolated browser 46382630127 and research validation 46382630176 still in progress at observation. Main verified unchanged `663729fb69285f60f704f7e53988d0aafc2991fd`; no merge/deploy requested. Local clone DNS failure; no screenshots of unimplemented UI. Pure evidence commit is not a new tested source.

## Full report amendment continuation (2026-11-30)

Draft PR #11 on `feature/report-amendment-review-full`, based on main `663729fb69285f60f704f7e53988d0aafc2991fd` after already-merged PR #8. This increment changes intake choices and observed-version checking, expands the dynamic intake matrix and adds stale-form HTTP assertions. No full result/date application, global withdrawal shutdown, shared UI, Chatbot or E2E acceptance yet. Graphify source 433265acb4ca6c6f56be6eef44127845f7214090 stale by Compare; workflow-graph topic plus direct source reads used, exact retrieval tokens/time unavailable. Local clone DNS fails; remote CI required. No main changes, deployment, production DB or paid model requests. Existing N2/N3 state unchanged. Independent document receipts and fresh Graphify artifact pending.

## V9 post-main regression repair candidate (2026-11-30)

Base main: `3ab98aea5040ed7d1ee3fbc0943eafbe88ad0dec`. Real CI run 46335721748: 34 weekly tests, 2 failures (legacy vaccine link and related schedule), 19 workflow tests, 1 failure (manager-review guidance). Run 46335721758: 1 frozen evaluation test failure (six physical-care cases) and 3 draft-suite failures (idempotent identical requests, mixed-mode replay, registry inventory). Frontend builds and Graphify build succeeded; deploy skipped. Prior graph metadata 433265acb4ca6c6f56be6eef44127845f7214090 is stale for this base; direct source/CI log review used.

Candidate changes: prevent showcase seed from contaminating isolated weekly fixtures, keep clinical-void safety blockers; bind withdrawal receipt fingerprint to login, verify concurrent retries return the exact same receipt and one withdrawal only, reject other-login reuse; mixed modes compare live replay to both previews and still require only one winning transaction; keep explicit manager review guidance on blocked reports; verify all 11 registry names, role and model exposure. No production database, paid Gemini, Vercel settings or frozen research dataset modified.

Frozen v2.0 conflict (reversal-16/17, 26/27, 36/37): old corpus expects successful direct employee withdrawal of physical care reports; V9 requires manager evidence and protects actual care. Retain original dataset, expected results, fingerprint and 100% threshold, and report these as failures. Do not mark the frozen evaluation passed or deploy without matching required evidence. A separate predeclared policy acceptance version needs review; no lowering or bypass of research/deployment gates. This candidate is awaiting actual GitHub Actions results; no complete acceptance claim.

# 需求與驗收進度

**最新：E-28（受驗 a6ec55a）。** 現行六項集中 Workflow 全綠，圖譜成功生成；下方第一份群組表與百分比是歷史快照，現行狀態以本節與文末 E-28 為準。原始完整分母未知，不宣稱整體百分比。

| 階段 | 現行狀態 |
|---|---|
| P1 | 189 自建案例及 15 家族分割已驗；189 獨立家族 B-07 未完成 |
| P2 | Router、DST、Slot、CAS 實作及集中回歸通過；全標註覆蓋仍有限 |
| P3 | 三模式離線／Mock 通過，真實 Gemini B-03 受阻 |
| P4 | 實例圖、指派、交接、唯讀與角色等現行回歸通過；全條款待核 |
| P5 | 交易安全與雙歷史 Migration 現行回歸通過；全條款待核 |
| P6 | 現有案例、21 E2E、12 視覺及六組 Dry Run 驗收通過；獨立盲測受阻 |
| P7 | 現行離線與 Mock 配對統計達已標註門檻；真實實驗與獨立盲測受阻 |
| F | 已保存同一受驗 SHA 的 CI、產物及報告；B-03/04/06/07 未解除 |

狀態限 `NOT_STARTED`、`IN_PROGRESS`、`IMPLEMENTED`、`TESTING`、`VERIFIED`、`FAILED`、`BLOCKED`。標為 VERIFIED 前須連結實際證據。使用同一分母分別計算已實作（IMPLEMENTED／TESTING／VERIFIED）、已驗收（VERIFIED）及受阻（BLOCKED）。FAILED 單列，修正後重新驗證。

| ID | 需求 | 狀態 | 證據 |
|---|---|---|---|
| P1-01 | 審計 189 筆的獨立家族 | VERIFIED | E-01 |
| P1-02 | 初始狀態、角色、任務依賴、對話、意圖、狀態、資料庫、安全條件 | VERIFIED | E-01 |
| P1-03 | 保留 94／38／57 且家族無交集 | VERIFIED | E-01 |
| P1-04 | 固定時鐘、逐案 SQLite 隔離 | VERIFIED | E-01 |
| P1-05 | 格式、完整性、重複、洩漏驗證 | VERIFIED | E-01 |
| P1-06 | 事前凍結驗收門檻與指標 | VERIFIED | E-01 |
| P1-07 | 保留既有回歸 | VERIFIED | E-02 |
| P1-08 | 保存版本、SHA-256、測試結果 | VERIFIED | E-01 |
| P1-09 | 區分自建與外部盲測來源 | VERIFIED | E-03 |
| PM-01 | 建立永久開發文件 | VERIFIED | E-04 |
| PM-02 | Checkpoint 欄位及實際快照 | VERIFIED | E-04 |
| PM-03 | 事件保存與遠端持久化 | VERIFIED | E-05 |
| PM-04 | 永久恢復規則 | IMPLEMENTED | AGENTS.md |
| PM-05 | 唯一需求 ID 及證據狀態 | VERIFIED | E-04，僅涵蓋已取得規格 |
| PM-06 | 凍結資料與共用 API 台帳 | IMPLEMENTED | MASTER_PLAN.md、TEST_EVIDENCE.md |
| PM-07 | 延續 Goal 與工作 | IMPLEMENTED | 新 Goal active，第一階段證據保留 |
| P2-01 | 八類 Intent 與各入口共用分類 | VERIFIED | E-08 |
| P2-02 | 八態 FSM、合法轉移、草案決策 | VERIFIED | E-08 |
| P2-03 | Entity／Slot、多輪、變更、過期與權限 | TESTING | 共用候選詞、保留既有任務、日期、回報槽位與覆核 |
| P2-04 | Session CAS、並行與逐輪正反驗收 | VERIFIED | E-08 |
| P3-01 | 三模式與正式業務共用、混合路由及模型安全 | NOT_STARTED | |
| P3-02 | 逐輪模型遙測及統一離線、Mock、真實介面 | TESTING | 本機 Mock 逐輪遙測先行，CI 與研究介面待接續 |
| P4-01 | 實例圖、任務依賴、角色交接與入所期間 | TESTING | 實例圖、共用正式指派檢查、唯讀及頁面驗證，集中 CI 待核對 |
| P4-02 | 正式業務／指派驗證、頁面上下文、唯讀副作用 | TESTING | 實例圖、共用正式指派檢查、唯讀及頁面驗證，集中 CI 待核對 |
| P5-01 | 草案／預覽綁定、原子反向交易與並行 HTTP | NOT_STARTED | |
| P5-02 | 歷史 Migration、復原及零不安全交易 | NOT_STARTED | |
| P6-01 | 凍結案例回歸與 E2E、跨角色、視覺／DOM／手機 | NOT_STARTED | |
| P6-02 | 100／1,000／10,000 規模多層 Dry Run | NOT_STARTED | |
| P7-01 | 三個 SHA、三模式、公平與原始結果 | NOT_STARTED | |
| P7-02 | 實驗統計、分類、任務、安全與延遲 | NOT_STARTED | |
| P7-03 | 付費實驗入口、官方定價、持久化原子限額及實驗 | NOT_STARTED | |
| P7-04 | 獨立盲測資料與執行 | BLOCKED | B-04 |
| F-01 | 最終需求矩陣、精確 SHA 全部 Actions 及 Artifacts | NOT_STARTED | |
| F-02 | 37 項最終研究報告、重現指令、推送與 Draft | NOT_STARTED | |

目前群組口徑共 34 項，已實作 23／34（67.65%），已驗收 16／34（47.06%），受阻 1／34（2.94%）。各群組使用 MASTER_PLAN.md 及原始 Goal 的條文逐項驗收。

補充盤點（遠端基線 a41d90586e2ee271f0b9576e2700b193a256ecea）
- 本機 HEAD、指定遠端分支和 Draft PR #4 的 head 一致。PR 開啟且仍為 Draft。無執行中或排隊的分支 Actions。
- 第一階段沿用 E-01 至 E-03。最近六項 Actions 全綠的是 af7c390。最新基線四項成功，Chat agent 回歸和研究視覺失敗，詳見 E-10。
- 四份未提交檔案：backend/chat_agent.py、backend/chat_drafts.py、backend/test_chat_agent.py、tests/test_chat_report_drafts.py。包含第五階段遷移原子性、唯讀草案狀態及並行反向操作測試。
- 先處理第四階段唯讀連線回歸。原因已從 Run 日誌和評估 fixture 核對：fixture 重用同一連線，離開 SQLite transaction context 不會還原 query_only。視覺比較另有 15 像素差異。
- Gemini 已對帳 0 次、0／0 tokens、USD 0。跨歷史總量仍未知。僅以執行成功狀態無法推定 API 用量，維持停用。

| 階段 | 已實作群組 | 已驗收群組 |
|---|---:|---:|
| 1 | 9/9 | 9/9 |
| 2 | 4/4 | 3/4 |
| 3 | 1/2 | 0/2 |
| 4 | 2/2（回歸失敗） | 0/2 |
| 5 | 2/2（本機實作待驗） | 0/2 |
| 6 | 2/2（部分驗收內容已實作，視覺失敗） | 0/2 |
| 7 | 2/4（部分比較已實作，付費與盲測待辦） | 0/4 |
| 最終 | 0/2 | 0/2 |

此表以既有群組為分母，共 27 組，已驗收 12/27（44.44%）。含文件管理群組為 16/34（47.06%）。原始逐條完整清單尚未定位，因此無法以群組比例代表逐條完成度。

???? SQLite ???????????? 10/10???????? 0??????? SHA ? Actions?

SQLite 修正與 P5 本機驗證已提交並推送至 6345d22c31fcbc6b0540e8620691af0c492d0893。六個集中 Actions 已開始，見 CHECKPOINT.md。

持久化規格分為八階段及 34 組需求矩陣。中間 SHA `6345d22` 正式證據見 E-12，研究視覺仍失敗；原始逐條缺口見 B-05、B-06。

P6 視覺測試已新增對稱的 Chromium 合成與色彩條件，將送同一組集中 Actions 驗證。

已下載並逐案配對 6345d22 的 3 模式與 2 個固定歷史後端，另核對 3 個乾跑規模。離線比較與限制已寫入 FINAL_REPORT.md，正式模型與最終驗收仍待。

P7-02 逐案安全報告已記錄每條凍結安全斷言，缺漏為 false 並計入安全失敗。裝入隔離暫存依賴後本機開發集通過 94／94 任務與 94／94 安全。完整矩陣等新 SHA。

P7-02 的離線安全分項在 270f7a2 的三模式各 189／189（E-17）。正式模型、跨歷史的同口徑安全比較、其他指標與最終受驗 SHA 尚未完成。

## 剩餘需求稽核
- R6-03／P6-02 TESTING。Dry Run fixture 重現已修正，集中量測與真實複雜圖待驗。沿用階段一凍結資料與有效離線證據。
- R6-02：原始 18 項已由 SHELTER_REMAINING_REQUIREMENTS.md 恢復，目前瀏覽器只有 1 個既有流程；逐項實作待補。
- R7-03 BLOCKED（真實執行）。優先完成累計預算和歷史核對，同步推進不呼叫模型的工作。

- R6-03 TESTING。已加入真實多層／分支／共享來源依賴圖；記錄逐次延遲、影響、釋放工時及整庫 SHA。待 GitHub Actions 六組資料。

- R6-02 TESTING。18 項加修正、重新入所及既有流程已接至瀏覽器 CI，逐項結果待驗。
- R7-03：歷史未對帳，真實執行 BLOCKED。Git 帳本契約與 SQLite 每回合預留測試本機 4／4；正式入口與版本/價格綁定尚待接線。

- R6-03 VERIFIED at 499fcd7（E-20）。最終 SHA 仍須重驗。
- R6-02 FAILED at 499fcd7，21 項有 8 錯誤；已依正式日誌修正待重試。
- R7-02 TESTING。新增逐輪原始證據和配對分析；觀察與標籤缺漏分開。
- R7-03 BLOCKED（歷史未對帳）。新增實際 HTTP Runner 的受控輸運和明確 opt-in；普通 PR 不運行。

- R2-03 TESTING。新增候選數字選取、錯號、重指派拒絕；R2-01 增加否定報告分類回歸。快速測試 3/3，等待 CI。
- R5-05 TESTING。新增歷史 2ff70dc、9d76b85 實際資料庫啟動、升級、重啟與寫入驗證。
- F-02 IN_PROGRESS。37 款章節已建立，外部與最終 SHA 結果明示缺漏。

- R4-02／R4-03 TESTING：放置結果沿用相同正式驗證，聊天可顯示多項實際阻礙。任務圖與報告支持相同的入所、日期、角色驗證；本機兩個 HTTP 快測通過。

- E-23：R6-02 已具 21/21 中間 SHA 證據，新增原生回報與同登入分頁重驗。R5-05 固定兩個歷史 SHA → 現行 API 升級通過。R5-04 新增故障注入與實際並行兩種逆向，快速檢查 2/2。最終 SHA 尚待驗。

- R2-01／R2-03／R3-02 TESTING。Agent 和唯讀入口共用事件，受驗任務的序號可在唯讀插入後延續；受限語意 fallback 使用同一已授權候選，須由使用者另行選取並確認。新增 Mock 正反例，等待集中 CI。

## ChatGPT 接續：Graphify 與集中研究指標
- 46232696901 build/publish 均成功；保存永久 GRAPHIFY.md 及七份局部索引。b57ab9b 六項集中 CI 成功，圖譜產物 93fdd0e。
- R7-02 TESTING：補分析安全分母、未知遙測、分類標註覆蓋、配對資料一致性及 CI 統計 artifacts，待同 SHA 實測。原凍結 v2 未變。
- R6-02、R6-03 有同 SHA a8397fb 的瀏覽器與研究成功證據；最終新 SHA 仍需核對。R7-03/盲測及原始家族缺口仍受阻或未完成。

- E-27：2a195f3 六項 CI success，離線及 Mock 三模式各 189 任務、189 安全；Intent Macro-F1 0.928229665（未達 .95），開發集已標註意圖無錯；禁止使用保留集逐例調參。274/288 輪意圖、192/288 結果及兩種槽位、212/288 DST 有標註。新增 6 分析測試。新開發例驗證唯讀插入及純操作教學意圖，待測。


E-28：上述最新結論與完整 Run 及量測證據見 TEST_EVIDENCE.md、FINAL_REPORT.md。Graphify 新圖已隨最新程式建置：129 檔、1699 節點、4195 邊。受驗 a6ec55a；圖譜 3bb92c3。下一步從 B-03/04/06/07 及矩陣尚未逐條驗收要求接續。不可重複使用保留集調參。

## 新計畫 2026-11-29（與舊 P1–P7 獨立）
| ID | 階段 | 狀態 | 證據 |
|---|---|---|---|
| N1 | Graphify 核對、重建、定位 | IN_PROGRESS | main 945d5a3；compare a6ec55a...945d5a3；N-B01/N-B02 |
| N2 | Hybrid Agent 完整解析及 300 筆自然語言驗收；零視覺變更 | NOT_STARTED | N1 gate |
| N3 | 兩角色實際瀏覽器、UI/UX、響應式與無障礙改善 | NOT_STARTED | N2 gate |
| NF | 同 SHA 全套驗收、正常整合 main、部署檢查 | NOT_STARTED | N1/N2/N3 gates |

## 新計畫最新狀態（覆蓋上方新計畫初始狀態）
| ID | 狀態 | 證據／下一步 |
|---|---|---|
| N1 | DONE | N-E02：重建及核對圖譜，原始碼定位完成 |
| N2 | IN_PROGRESS | N-E03：第一批受限結構化照護解析、五項新增回歸；全六項既有 CI success；完整 Registry／自然語言300／query temporal fallback／聊天逐像素與完整新指標仍缺 |
| N3 | NOT_STARTED | N2 門檻未滿，未修改前端 |
| NF | NOT_STARTED | Draft PR #6；未合併 main，未部署新版本 |

## 2026-11-29 接續：Graphify-first 強化及 N2 開發集
| ID | 狀態 | 證據／下一步 |
|---|---|---|
| N1/Retrieval | DONE（工具、索引及CI機制）；量測持續 | N-G01；來源指紋、16 topic、module pages、有界 query/read、record ledger；下一任務記錄完整量測 |
| N2 | IN_PROGRESS | N-E04、N-E05：唯讀時間 fallback、300候選案例及180開發集已執行；意圖品質仍不足，補完整 Registry、複合意圖／實體／DST／缺槽位、正式凍結及新指標 |
| N3 | NOT_STARTED | N2 門檻未滿，不修改前端 |
| NF | NOT_STARTED | Draft PR #6，main 未合併 |


## Document synchronization increment
Document tooling D-E02/D-E03 verified incrementally; active state in [CHECKPOINT](CHECKPOINT.md).

- D-E05: four document-tool increments now have latest 12/12 contract tests and nine workflow successes. Strict gate and full review coverage remain pending; active state in CHECKPOINT.md. N2 baseline rerun unchanged.

- Document sync continuation: history protection, explicitly pending receipts, runtime OpenAPI/Function Registry snapshot and fresh Graphify diagnostic submitted for CI. Full review remains outstanding.

- D-E06 remote verification completed; fresh strict diagnostic correctly rejects pending reviews. N2 registry/slot resume increment submitted, full scope remains pending.


## Latest continuation (N-E07 / D-E07)
N1 done; document sync lifecycle/runtime contract and fresh audit verified incrementally, strict acceptance incomplete. N2 IN_PROGRESS: eight high-level functions, safe slot resume and explicit improvement candidate, 139/235 intent and 81/180 dev exact, 86 draft tests; all nine source workflows success. N3/NF NOT_STARTED. Latest tested SHA 2e70a6fd1383fe923070b869433e510342f409a9; see CHECKPOINT.md and TEST_EVIDENCE.md. No corpus freeze or validation/held-out candidate execution.


## N3 authorized early start
N3 IN_PROGRESS on explicit user instruction 2026-11-29; N2 IN_PROGRESS, NF NOT_STARTED. Capture independent six-width baseline before frontend changes. No acceptance waiver.

- N3-01: scoped resource assignment and caregiver report interaction changes submitted; N3 remains IN_PROGRESS; no final acceptance yet.

- N3-01 actual source 1b580ba345450a3739a67883a9d61890ff74955a; 8/10 workflows success at checkpoint; any running workflow is not accepted. Separate fixed-source baseline 46253868922 in_progress. See evidence and active checkpoint.

- N3-E01 verification completed: all 10 GitHub Actions workflows succeeded at 1b580ba345450a3739a67883a9d61890ff74955a. Browser acceptance 46254283219, job 141319266820: both new N3 interaction tests passed; 23 total tests, 38.232s, OK; artifact 15307920072. Responsive UX 46254283195, job 141319266641: 48 baseline and 48 candidate captures, widths 360/390/768/1024/1280/1440, document_overflow=0 and main_overflow=0 for both; artifact 15307586655. Research validation 46254283203 success. N3-01 verified for the scoped interaction and viewport tests; broad per-page review, visual differences, WCAG AA, performance, and complete N3 acceptance remain incomplete. N2 IN_PROGRESS, NF NOT_STARTED. No main merge or deployment.

- N3-02 submitted: shared navigation/current-page and design tokens, animal list/exit interaction, health contrast, expanded 78-pair screenshot comparison and historical N2 fixed replay; await exact SHA tests. N2 remains IN_PROGRESS.

- N3-E02: actual source 2d60d32822f79683b3ae39b88d3644a79c664b83; 10/10 workflows succeeded at snapshot. Document consistency 46256398517: success; Reversible care workflow regression 46256398436: success; Chatbot natural-language development baseline 46256398514: success; Hybrid workflow scenario acceptance 46256398570: success; Chatbot semantic router pilot 46256398453: success; Chat agent regression 46256398498: success; Chatbot research validation 46256398520: success; Chatbot isolated browser acceptance 46256398638: success; N3 responsive UX 46256398476: success; Graphify code index 46256392197: success. Graphify derived 69bd105912afbce0a7da21b2c4efcbbf604b89d8, source fingerprint 602e8cc67573562db9b78dfe50f79091975e7f15fc527f3f8d8f6929c98ade27; 148 files/2034 nodes/4843 edges. Browser job 141325873407: 25/25 passed, both new role navigation and filter/exit cancellation tests OK; artifact 15307164808. Frozen Hybrid offline job 141325873282 and mock 141325872678: both 189/189 task acceptance. Document job 141325873641: 17 tests, errors=[]; draft only. Historical N2 fixed visual replay job 141325873152: 12/12 exact (fixed 2e70a6f source, NOT current N3 candidate). N3 paired responsive run 46256398476 job 141325872713 status=completed, conclusion=success; expected 78 pairs, not yet verified from logs. Selected CSS contrast calculation on white: #728295 3.93, #8797a8 2.99, #526579 6.01. Full WCAG and user studies not certified. N2 remains unverified; NF NOT_STARTED; no main merge/deploy or paid calls. Graphify-first design-system and navigation indexes and bounded source reads; aggregate retrieval tokens/time unavailable. Next: collect final paired evidence; accessibility audit, chatbot UX and remaining per-page acceptance.

- N3-E02 final paired evidence: all 10 workflows success at 2d60d32822f79683b3ae39b88d3644a79c664b83. N3 responsive UX 46256398476 job 141325872713, artifact 15308331361: 78 before and 78 after captures, 78 unmasked diff images; 4/78 pixel exact, 78/78 sampled landmark geometry exact, document/main overflow 0/78 before and after; small target diagnostic 2434 before and after (repeated viewport appearances, not unique controls or WCAG violations); navigation median 797.22/803.13 ms diagnostic, not benchmark causality. No screenshot-by-screenshot human visual review claimed. N3-02 scoped automated acceptance passed. Full WCAG audit, target-size and actual usability/interaction-cost tests, chatbot UX and remaining per-page review pending. N2 IN_PROGRESS; N3 IN_PROGRESS; NF NOT_STARTED. No main merge or deployment.

- N3-03 submitted: chat recovery/clear/scroll, localized animal forms and camera focus, evaluation table regions, shared target sizing and paired axe WCAG diagnostics; exact CI evidence pending. N2 remains unverified; NF not started.

- N3-03 supplement: correct browser combobox locator (ARIA snapshot confirmed localized control); audit-derived sidebar contrast, actual login and caregiver fixture, 320px extra reflow. New exact SHA CI required.

- N3-03 evaluation env fix: Stage2 endpoint 500 in prior paired artifact due missing LightGBM in CI, confirmed backend requirements already declare it. Install existing requirements in N3 workflow, assert actual evaluation section. b2027de browser 27/27 success (46258396210), 9 workflows success, responsive 46258396176 awaiting result. N3 not yet final accepted.


## N3-E03 final remote evidence (2026-11-29)

Source `76621233a4ad275b957e8585fbbbc5c7134a7236`; all 10 workflows completed success: Document consistency 46258978003; NL development 46258978031; Hybrid workflow 46258978045; Agent regression 46258978054; semantic/Mock 46258978060; reversible care 46258977995; research validation 46258977998; isolated browser 46258978001; N3 responsive UX 46258978023; Graphify 46258973617. Graphify derived `b1084b1a891673aefe3a387af87405728b62912d`, source fingerprint e5f88c0b55c758ea84ffaa1f14c24afa94ddb0e95c66f1dfd2cd9e6a0b20c432; 149 files, 2054 nodes, 4891 edges. Browser job 141334040064: "Ran 27 tests in 38.831s", "OK". Hybrid offline job 141334040482 and Mock job 141334040452 each passed 189/189 task cases. Historical N2 fixed-source replay stays independent.

N3 responsive job 141334039979, artifact 15308678634: 98 paired initial-page/overlay captures at 320/360/390/768/1024/1280/1440; before/after document overflow 0/0, main overflow 2/0, page errors 0/0. Axe-core 4.10.3 before 325 violating node observations (318 contrast, 7 scrollable-region-focusable; 65 unique page/rule/selector), after 0; incomplete observations 559/586 (after: 488 contrast, 77 aria-valid-attr-value, 21 aria-prohibited-attr). Small-target observations 2679/21; after: dashboard Google API quota link including chat overlay (14 appearances), resource skill filter checkbox (7). These are diagnostics, not 21 unique WCAG failures. Geometry exact 33/98, pixel exact 0/98, intentional N3 visual differences not masked. Navigation median 772.31/777.385 ms. Two scripted journeys each 12/12 success in both versions: animal lookup 4 actions, median 359.205/335.715 ms; first-use guide 3 actions, median 160.14/156.94 ms. Scripted timing is not human usability or production performance evidence.

Downloaded artifacts: N3-E02 15308331361, N3-E03 earlier 15308394584, expanded 15309476927, final 15308678634. Earlier 98-pair source b2027ded had all 10 workflows successful, zero automated axe violations, but model evaluation returned 500 because the visual runner omitted declared LightGBM dependency. Final source fixes only CI dependencies and loaded-state assertion after b2027ded; final before and after backend logs show /api/stage2/evaluation?days=30 HTTP 200, zero HTTP 500; visually reviewed all seven actual loaded evaluation captures, plus all 98 prior candidate contact-sheet views across seven widths. No model data fabricated. Initial TS1005 and ARIA locator failures corrected and retested; historical failures retained.

N3 implementation and scoped remote acceptance complete. Full N3 gate remains IN_PROGRESS: axe incomplete observations need manual criterion review; actual assistive-technology/physical-device and representative-user usability validation were not performed. No full WCAG 2.2 AA certification. No merge or deployment: N2 incomplete and strict document reviews still pending. NF NOT_STARTED. Paid model calls this increment 0; no production DB writes. Main SHA 945d5a3b35774aa838f5cf11b941126c80eaa969 remains Vercel success for the existing version only; Draft PR #6. Next acceptance work is manual accessibility/physical-device verification, not another ungrounded frontend rewrite. Dependency installation log also reported existing npm audit findings (5 moderate, 1 high, 2 critical); not remediated as part of N3; separate review before final deployment. Exact Graphify retrieval tokens/elapsed unknown.

- 2026-11-29 deployment gate: PR #6 merged to main ad8ad1befb377f0f54f848edec3363811a52f914 by explicit user authorization. Vercel reported deployment rate limited; prior formal N2/N3/document reviews still open. New scoped release branch release/deployment-gate-20261129 adds no application feature changes, disables automatic Vercel Git deployment in both configs, adds gate tests/build/evidence/production workflow. Requires owner configuration of Vercel secrets and enable variable; CI evidence and status pending. No provider request intended for bootstrap. See stages/DEPLOYMENT_GATE.md. Previous active N2/N3 checkpoint retained as historical work state; new research work must use fresh actual branch/PR.

## Deployment gate evidence (2026-11-29)
Source 433265acb4ca6c6f56be6eef44127845f7214090: GitHub Actions 46262947510 completed success. Plan job 141346489043: 18/18 contract tests, actual plan runtime_changed=false, runtime_paths=[], gate_changed=true; runtime fingerprint e9048323feba3b895d854ae6cd9ee50051466eee2573e79295fe90dcd367dc0e; artifact 15310778228. Frontend build and Vitest job 141346533321 succeeded (1 test file, 1 test). Evidence job 141346533272 checked actual GitHub Actions on matching ancestor 76621233a4ad275b957e8585fbbbc5c7134a7236: ten successful workflows, evidence fingerprint 1e52c145527d3efe8eecf22f0dfd0b6a5314052a0a06f3c38d713c7b8575d815; artifact 15310692314. Deploy job skipped as required, zero provider deployment requests from gate. Graphify run 46263145249 build/publish both success; generated tip dfe8b5b7e4774db1a09b6b0eeae64abb70c0bdb5, metadata source 433265acb4ca6c6f56be6eef44127845f7214090, fingerprint 7ab3bf9cc22f610834f6efde6e264b81a2d313fa1857cf1eceb865847928f78c, 152 source files, 2215 nodes, 5204 edges. Fresh document audit passed normal gate; strict diagnostic exit 1 retains prior research/document acceptance gap. Only generated index differs from tested source. Both Vercel configs disable Git auto deployment; no existing application changes or route/build setting changes. Owner activation requires VERCEL_TOKEN, VERCEL_PROJECT_ID, VERCEL_ORG_ID and VERCEL_DEPLOY_ENABLED=true; connector cannot verify/set these secrets/variable. Live production API and rate-limit recovery not verified. Existing rate-limited main release ad8ad1b not silently retried. One normal fast-forward to main requested; no force push. See stages/DEPLOYMENT_GATE.md for activation, evidence and recovery. Graphify-first verified old source fingerprint by compare to prior main, read INDEX and bounded browser/CI source; exact retrieval token/time telemetry unavailable. No paid Gemini or production DB access.

## V9 recovery follow-up (2026-11-30)

Verified remote source `cdbb1d8701e86d0e1f258973e1dac99315f78a9d`: weekly 33/34, care dialogue 13/13, chat workflows 19/19, followups 12/12, draft regression 86/86, browser 26/27, frontend builds success. CI runs 46337627758, 46337627766, 46337627868. Frozen direct-withdrawal cases 16/17, 26/27, 36/37 failed in all three modes; historical comparison unchanged. Graph benchmark 100/1000/10000 and document audit failed. The earlier five of seven regression methods are fixed. No deployment success evidence.

Candidate: restore completion-vs-correction distinction for nonphysical observations using explicit retained-observation journal events; preserve current-stay unstarted undated independent vaccine checks; benchmark fixture registers actual synthetic report identities; new `v9-manager-verified-synthetic-misreport` execution policy adds unauthorized-direct-withdrawal rejection, employee correction request, manager evidence review and exact clinical void when needed, then approval. Original 189 rows, split, final assertions and 100% thresholds unchanged; original execution path remains selectable via `--reversal-policy v2-direct-withdrawal`, and paid experiments retain original policy. Paired analysis rejects mixed execution policy. This is new product acceptance execution, not a new measured result of frozen research v2.0. No paid API or production DB. N2/N3 independent acceptance and strict review remain incomplete.

## V9 second-round remote evidence (2026-11-30)

Source 684580d508b27da8efc5408d7f6baf86d24116e3: all 34 weekly schedule tests, 13 care dialogue, 19 chat workflows, 12 followups passed (46339176177); Chat Agent backend and frontend jobs succeeded (46339176257), draft suite 86/86. Browser 27/27 passed (46339176158); new-policy offline three modes 189/189 each (46339176338); semantic pilot and mock all succeeded (46339176193); normal document audit success (46339176372); natural-language development baseline success (46339176233). Vercel gate plan tests success, actual deploy skipped (46339176181). Graphify and N3 UX did not trigger on this branch; new candidate fixes those missing evidence triggers and adds formal recovery/property tests. No thresholds removed. Current source research validation still running at observation. Original frozen v2 direct execution failures remain historical evidence; revised execution not comparable. No production DB, paid Gemini or deployment. Strict final N2/N3 remains not accepted.


## Amendment UI candidate (Draft PR #11)

Employee completed report cards now open the existing report dialog in amendment mode, with server-supplied options, current result/note, observed version, reason, optional date and evidence reference. Existing photos are displayed, not uploaded through this candidate. Manager resource page lists requests and permits preview/reject and explicit per-task retain confirmation for the supported note-only apply. Direct withdrawal buttons removed from these two pages; legacy API, Chatbot and clinical correction flows remain outstanding. Browser tests replace obsolete direct-withdrawal UI assertions with amendment cancel, approval and stale preview/reject assertions; existing backend legacy tests retained. No result/date approval, full dependency choices or full acceptance claimed. No changes to production deployment settings. Previous source completed 9/11 workflows; document and Graphify document audits failed. New exact SHA CI required.


## Amendment UI remote evidence (2026-11-30)

Source f9754ee3fbac522d5b1c0b8dc1fe265ae6315424: Reversible care workflow regression 46386049649 and Chat agent regression 46386049463 success. Browser run 46386049533, job 141736519886: frontend unit/build step success, 27 tests with 3 errors (24 passed), cancel test passed. Two strict-mode ambiguous navigation locators and a remaining obsolete reversal helper call fixed in follow-up; retain legacy API clinical assertion until backend retired. Browser artifact 15361170783. Document consistency 46386049522 failed care/semantic/n3 reviews; Graphify 46386049475 failed document audit. No check weakening, no frozen corpus edits. Main unchanged, no deploy. New exact SHA required for follow-up.


## Result/clinical-date transaction candidate (PR #11)

Version-bound result application, effective observation overrides, explicit scoped task cancellation/retention and mandatory new target addition/reuse, with clinical-date delegation to the existing audited verified-fact service. Physical outcome changes with unresolved facts remain blocked; no procedure performed or records invented. Task cancellation retains rows and releases placements; old dependency edges archived in report events. Manager UI exposes allowed decisions. Tests add health result cancellation and re-add without reviving cancelled tasks; previous intake nonmutation assertions preserved. Exact source CI pending. Legacy withdrawal and Chatbot retirement still outstanding. No claim of full acceptance.


## Versioned evaluation separation candidate (2026-11-30)

Source ab8693cef48b492d3d1f446c048e56dae83bda18: current operational contract is independently required at 100% and all safety assertions in offline and mock modes. The legacy v2 workflow/paired metrics and isolated evaluation test are replayed unchanged against fixed V9 source 684580d508b27da8efc5408d7f6baf86d24116e3, rather than expecting retired withdrawal behavior on the new service. Historic failures on the new source remain evidence. AI evaluation page executes the current isolated operational 189 cases, labels its policy and source digests, and uses a new cache key; semantic metrics remain explicitly scoped to the 149 annotated unchanged cases. No thresholds, original corpus, Vercel settings or real Gemini modified. New CI evidence pending; no release approval.


## Verified omission correction candidate

A failed vaccine/deworm report can be amended to successful only after a manager verifies occurrence, the employee provides a clinical date within the original stay/report interval and evidence, and the service proves no conflicting same-stay records or clinical reports. Preview is read-only; the approval writes a new exact clinical row and immutable origin/amendment event in the same savepoint as the effective report and task decisions. Existing rows are not adopted or overwritten. This uses the existing clinical amendment ledger with null before-image; clinical date and void readers include that exact origin. New HTTP rollback, duplicate and missing-evidence tests require remote verification. No unverified physical outcomes enabled. Gemini not required for this scope.


## Offline clinical correction dialogue extension

The bounded collector distinguishes original report date from explicit proposed clinical date, accepts date/evidence/note slots, resolves relative dates before confirmation, and binds the exact date/evidence to the observed report version and session. A failed vaccine/deworm outcome proposed as successful prompts for the missing clinical date and evidence; no business data changes on chat submission. Read-only animal-name status filtering is scoped before rendering localized statuses. Tests cover modified confirmation, pending requests, other-owner exclusion and no medical writes. No Gemini required; unrestricted free-form interpretation remains outside the tested contract.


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

PR #16 continuation: rechecked ce2a3af5 (10/12 PR workflows successful, N3 complete). Reproduced the Graphify scoring and related-file retrieval limitations. Added deterministic numbered read dependencies and bounded scheduling/knowledge refinements with isolated regressions. Cross-task development follows the owner's request to switch tasks when blocked. Formal acceptance order and the six required maintainer reviews remain in force.

Administrative replay fix: on source 0011bf7a the next pending preview became stale after replay of a prior committed action. Isolated regression now preserves the original session version and verifies two exactly-once correction rows across both actions.


### T12 CI repair (2026-12-03)
- c098ef4 syntax/import failure; d6b4d25 regex corrected. Care 47064346863/job 144107389293: `CORE_CHAT_EVENT_CONSTRAINTS_DEV missing_baseline=1 missing_event=1 invalid_grammar=3 verified_event_types=3 stale_apply_rejected=1 consumed_event_assertion_rejected=1 model_calls=0`; `Ran 91 tests in 43.662s`; `FAILED (errors=1)`; metadata-only fixture `sqlite3.OperationalError: no such table: ai_chat_sessions`. Initialize existing chat migration in disposable fixture, unchanged assertions. Restore CHECKPOINT from intact c098ef4 and record this failure; no history deletion, acceptance or policy change. Next CI pending.


## 2026-12-03 — exact 28219c2 duration inventory
- Care [47067126379/job 144116892008](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47067126379/job/144116892008) PASS, 94/94 weekly in 39.318s, 291 aggregate executions. `CORE_DURATION_EVIDENCE_DEV observed_pair=1 no_start=1 reset_start=1 eligible_real_labor=0 read_only=1 missing_schema=1`. Actual isolated HTTP writers and CLI read-only byte preservation. No measured real labor, no solver policy change. Earliest start child pending exact CI.

## 2026-12-03 — PR16 UX isolation and Graphify publication

- PR16 UX-only 13325f7 exact browser 47122135688/144308652712 passed 35/35 in 96.089s, including actual Chromium Accessibility Tree and nested report/camera modal isolation; Document and Graphify ordinary builds passed. N3 responsive source run 47122135794 at observation: completed/success; paired drag passed. Committed Graphify 8364680 verified parent 13325f7, 199 generated-only paths, 178 indexed files/3119 nodes/7412 edges, exact fresh artifact 15730661946 graph and metadata blobs match. Latest bot head checks action_required. Add PR16 non-source premerge manifest to trigger exact final CI, preserve historical PR12 manifest. Physical device/screen reader speech observations still missing; no N2 work, no strict gate change, no merge, no provider deploy.


### P17 addendum CI observation — 2026-12-03
Tested source: `8d5886d1e8c598a4dc9c4f4659648f3f44b7ad73` (not the subsequent repair).
- 12 workflows finished: 9 passed, 3 failed (browser, document consistency, Graphify).
- Care: [run 47141938109](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47141938109), job 144379518981; 113/113 weekly tests passed, 52.285s; new-staff, skill scope and shift capacity impact markers passed, including no solver calls for preview, unchanged assignments, stale/duplicate rejection and preservation of completed work.
- Browser: [run 47141938313](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47141938313), job 144379738550; 37/38, 273.763s. Chat handoff passed. Resource-impact case failed at the final broad employee-name absence locator (11 matches remained). The reminder also renders legitimate candidate and capacity rows. This failure alone does not prove the target conflict remained or was cleared. Repair uses an exact affected-task ID row, checks its presence and reason before restoration and disappearance after restoration, and adds API verification of the same task ID; existing assignment, restored skill and zero solver/chat/apply assertions remain. New-head rerun required; no pass claimed.
- Responsive: [run 47141938122](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47141938122), job 144379519967; 98 pairs, zero overflow/small-target/axe violations/page errors; 585 axe incomplete checks, all located. Drag job 144379519621 passed. Physical device, screen-reader use and all new interactive states at every width are not independently verified.
- [Graphify run 47141938199](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47141938199): graph rebuilt, 178 files/3175 nodes/7535 edges, 32/32 and 7/10 retrieval checks, no regressions, artifact 15742929617. Workflow failed on semantic/care/n3/amendment review receipts; publish skipped. [Document run 47141938968](https://github.com/Yeargao/shelter_complete_ready/actions/runs/47141938968) failed on the same receipts. No receipt fabrication, gate bypass, merge, deploy, or production changes. Branch remains outside the existing improve/** publisher scope. New-head evidence pending.

### P17-DG on PR #17
Reproduced the four ca3193e9 document failures. The PR had zero review objects, main classic protection returned 403, available rule and ruleset lists were empty. Added a read-only migration candidate to the existing document registry and common CLI, generated page verification, regression fixtures and explicit PR workflow coverage. New browser cases cover staff creation and a lost cancellation response. Actual migration, maintainer approval, independent workload and production evidence remain open.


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


### P17 governance and X-04 continuation (2026-12-03 UTC)
- Exact 72e93a05: document lifecycle 48/48 in 0.373s (47167450739/144471335836); distinct scoped signed receipt namespace, scope/evidence/policy/epoch binding, expiry at ingestion, no resurrection and revocation. Exact 1c6a5a84: 51/51 in 0.525s (47167950309/144473115600); same-group pending challenge CAS and single-snapshot read; integrated operational shadow routes and explicit blockers. Ordinary review errors remain seven; no receipts fabricated. Graphify 47167950152 fresh registry 15757096313 and graph 15756449005, build fails ordinary audit; publish skipped. No active policy cutover or research threshold change.
- Re-read all three P17 original specifications; added X-04 actual HTTP composite fixture across two staff, three dates including a future assignment, skill/capacity and attendance changes, full/scoped/daily equivalence, urgent candidate equivalence, full DB dump read-only checks, assignments preserved, explicit restore, solver forbidden, and measured elapsed/check diagnostics. Candidate only, exact CI pending; no independent workload claim. Existing tests unchanged. External trusted signer/check identity, durable external anti-rollback storage, approved migration, full independent acceptance and publication still outstanding. No merge or deployment.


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
