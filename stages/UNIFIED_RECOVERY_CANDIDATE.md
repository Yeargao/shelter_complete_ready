# Unified report recovery: second offline candidate

Baseline: `b76aaf99d081dcda65f8b1b97dc56f677c9be4fb` (GitHub main, verified by connector). This is a cumulative candidate replacing the first offline package; not a production release. Do not deploy or push. The GitHub clone and codeload attempt failed in the isolated environment. The six existing files are transformed only after exact Git blob and clean checkout checks. Their relevant anchors were inspected in GitHub source and matched once. Full source transforms, production API integration, Graphify regeneration and frontend build are **not verified** until applied to the complete checkout.

## Implemented candidate scope

- `report_history.py`: previous independent report identity and event journal, plus SQL append-only triggers. Legacy data is not fabricated. This is not full event capture for every task or assignment operation.
- `care_recovery.py`: conservative care-fact attestations, field event capture and replay, report-instance downstream traversal/cycle detection, correction request transitions, operation replay, and durable in-app notification records. All writers reuse caller-owned SQLite transactions. The database does not independently attest that physical care occurred.
- `recovery_routes.py`: correction request creation/list/reject/withdraw and notification read/ack. Approval is deliberately not a separate mutation: it must accompany the existing withdrawal transaction with a fresh preview. Tests mount these actual route functions with a fixture authentication/schedule adapter.
- `report_reversal.py` (transform): common capability checks, fact protection, safe field-replay gating, and preview fingerprints incorporating new scoped facts and field events.
- `weekly_schedule.py` (transform): event and field capture on successful reports, protected rereport guard, replay and idempotency inside existing withdrawal transaction, cancellation notice, correction approval/obsolescence, route registration.
- `chat_workflow_queries.py` (transform): read-only correction status and withdrawal capability questions. Existing chatbot guidance still uses the same policy/preview helpers. No paid API calls made. Actual intent routing not tested.
- `api.ts`, `StaffHome.tsx`, `ResourcePage.tsx` (transforms): employee application/status/withdrawal, manager review/reject and preview-based approval, notification inbox, query invalidation. No CSS or unrelated layout changes; browser/TypeScript verification still required. Additional controls do affect the visible page when applicable.

## Important boundaries / safety decisions

1. A protected physical-care report or an unverified legacy/stay/field chain is blocked from general withdrawal even for a manager. An employee can still submit a correction request and a manager can reject it, but independent clinical fact correction and legacy reconciliation are not implemented. This deliberate fail-closed change can conflict with historical tests expecting automatic clinical deletion or reopening physical care; do not delete or weaken those tests to obtain green CI. No clinical facts are deleted by the candidate replay path.
2. Replay only covers captured animal health/vaccination/deworming/sterilization scalar fields, using an observed baseline and version comparisons. It does not reconstruct every clinical record, anomaly, schedule, assignment, or statistical projection. Unknown external writes block recovery. `intake_date` is a provisional scope key, not a stable independently generated stay ID; same-day readmission cannot be safely distinguished yet.
3. Downstream traversal is report-instance evidence for multi-level review; existing direct-child compensation still decides task cancellation. Full persisted AND/OR dependency groups, causal creation vs carry semantics, and recursive cancellation are not implemented. The new graph must not be claimed as a fully enforced DAG. Multi-level physical care and differing rerereports still require complete production verification.
4. Idempotency is actor/key/body-bound for withdrawal, with the preview ID as fallback key. The preview fingerprint incorporates new tables; full concurrent overlapping requests and all other mutation routes remain untested. No global aggregate sequence/version migration is introduced.
5. Outbox is an in-app, durable, deduplicated inbox with read acknowledgement, not a background delivery worker or external notification service. Existing assignment cancellation/availability calculations are reused; schedule and statistics consistency require integration tests.
6. The original plan preview copies the SQLite database; this is not replaced with a fully scoped snapshot engine. Performance and privacy implications need evaluation. The graph traversal is scope-filtered, but some historical lookups are deliberately conservative.
7. Existing care workflows, CSS, deployment config, and CI workflows are not rewritten. The plan's differences from legitimate existing deworming/sterilization branches still need formal acceptance. The complete four-domain branch matrix has not been run.

## Evidence

`python -m unittest discover -s tests -v` in the isolated package: 45 tests passed (15 report identity, 26 recovery service, 4 route fixture). Two fixed-seed model loops: 400 identity operations and 350 replay operations. No Hypothesis package was available. See `test-results.txt` in the package. `python -m compileall -q backend tests apply_local.py extend_integration.py` passed for package sources. Not a full Shelter regression test or a CI result. No production database used, no GitHub remote mutation, no Vercel deployment request.

## Next gate (complete checkout)

Use `apply_local.py <checkout> --check`, then apply only on the exact clean baseline. Inspect `git diff` and `git status`; run the new tests individually and all original reversible-care, chatbot, integration, frontend and document consistency tests unchanged. Rebuild Graphify with the existing pinned upstream procedure (GRAPHIFY.md); verify fingerprints and strict document review. No fake metadata is generated in this package. Before any remote push, independently verify current Vercel project/Git integration/variables/hooks and all workflows. This candidate is not authorized for deployment or main merge without full verification.

## References

- SQLite Transactions: https://www.sqlite.org/lang_transaction.html — “The BEGIN IMMEDIATE might fail with SQLITE_BUSY if another write transaction is already active on another database connection.”
- Microsoft Compensating Transaction: https://learn.microsoft.com/en-us/azure/architecture/patterns/compensating-transaction — “A compensating transaction doesn't necessarily return the system data to its state at the start of the original operation.”
- AWS Transactional Outbox: https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html — “The transactional outbox pattern resolves the dual write operations issue in distributed systems”.
