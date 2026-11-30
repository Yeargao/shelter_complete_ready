# Report identity / provenance increment (local candidate, not accepted)

Baseline: `b76aaf99d081dcda65f8b1b97dc56f677c9be4fb` (main).
This is a limited additive implementation for the requested unified reversal
infrastructure, not a production-ready reversal engine.

## Architecture and data contract

`weekly_reports` remains the existing active report projection with its original
five columns. The same writer transaction records independent report identities
in `weekly_report_instances` and appends events in `weekly_report_events`.
A partial unique index enforces at most one active report per task. Each new
submission receives a random 128-bit identity, including re-submission with an
identical timestamp and result. The withdrawal archive includes this identity.
`weekly_report_instance_dependencies` records links made by a verified new report,
including the child instance ID as passed to the old writer, normalized root, and
whether the child was created or an existing child was reused. Reuse is support,
not proof of causation. Historical task-level dependencies are not guessed or
backfilled into the new graph. The current policy still reads the old graph.

```mermaid
flowchart TD
  A[Existing report transaction] --> B[weekly_reports active projection]
  B --> C[Capture independent report identity]
  C --> D[Authenticated submission event]
  D --> E[Existing workflow and dependency writer]
  E --> F[Per-report dependency records]
  G[Existing withdrawal transaction and preview policy] --> H[Withdrawal event and status]
  H --> I[Existing withdrawal archive and compensation]
```

`REPORT_OBSERVED` records the observation at the current time, not an inferred
historical event. Existing active rows are marked `legacy_unverified` and their
historical intake period and user account are not fabricated. New authenticated
reports are marked `verified_submission` and record the intake date supplied by
the existing transaction (if known). This verifies submission only, never that
clinical care happened. Past withdrawal archives remain intact; no fabricated
historical event is produced. Other projection deletes or edits are recorded as
`REPORT_REMOVED_UNVERIFIED` or `REPORT_CHANGED_UNVERIFIED`; an edit does not
rewrite the captured original payload. Application writers append events; direct
DB administrators are not prevented from editing/deleting events in this increment.

Migration is additive, uses the caller's transaction, and does not use
`executescript` or commit. The initial active backfill uses a migration marker.
The partial unique index, report/animal and graph indexes support bounded lookups.
Existing preview fingerprint is extended with active report identities and their
recorded support edges scoped to the animal. No new API endpoints or response
contract, frontend, workflows, deployment configuration, or clinical rules change.

## Explicitly incomplete and risks

This patch does not implement authoritative report-level DAG traversal,
AND/OR dependency rules, stay IDs, stable child identity across deleted/recreated
task IDs, independent Care Facts, Care Fact Correction, clinical replay,
compensation redesign, idempotency response caching, correction approval FSM,
RBAC changes, notification outbox, assignment event capture, UI or chatbot
integration. `restore_clinical` may delete vaccination/deworming records under
its current conditions. Existing tests expect some erroneous medical records to
be removed. A separate reviewed Care Fact correction path is needed before
changing this behavior. Legacy unverified records are tagged but existing
withdrawal policy is not hardened by this patch. Do not deploy this candidate
or consider the medical safety problem solved. The current preview still clones
the database; this patch does not optimize that operation. Same-animal fingerprint
is conservative rather than stay-scoped. Existing task ID reuse may make a stored
child ID ambiguous in historical queries. No complete stay or task identity migration
has been performed. Direct SQL task/report primary-key mutations or REPLACE paths
are outside the tested supported writer contract. Audit data may contain report
notes, so access, retention, reset/backup and privacy rules must be reviewed.

## Evidence and verification

Graphify metadata source `433265acb4ca6c6f56be6eef44127845f7214090`;
GitHub compare to baseline shows two commits with only Markdown documentation
and graphify-out generated files changed. No allowlisted runtime code change in
that comparison. The new patch makes the source fingerprint stale; Graphify has
not been regenerated. Do not alter graph metadata by hand.

Base Actions runs (not candidate evidence):
- https://github.com/Yeargao/shelter_complete_ready/actions/runs/46263307675
- https://github.com/Yeargao/shelter_complete_ready/actions/runs/46263307649
- https://github.com/Yeargao/shelter_complete_ready/actions/runs/46263307618
  (plan/build successful, deploy skipped)

Local isolated SQLite tests: 15 passed, zero failed; deterministic model sequence
400 operations within one test; two-connection lock and unique active identity,
rollback, migration, provenance, unrelated report isolation. No Hypothesis,
FastAPI integration, frontend, or full production database migration exercised.
Tests use minimal relevant schema, not the full project DB. See bundled log.
No candidate commit, push, PR, Actions dispatch, or Vercel call. Direct git clone
was blocked by DNS. The exact patch anchors were checked against pinned GitHub
file content; the complete checkout integration remains untested.

References:
- https://www.sqlite.org/lang_transaction.html : “The BEGIN IMMEDIATE might fail with SQLITE_BUSY if another write transaction is already active on another database connection.”
- https://www.sqlite.org/partialindex.html : partial unique indexes.
- https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing : “Append-only event storage provides an audit trail that applications can use to monitor actions taken against a data store.”
