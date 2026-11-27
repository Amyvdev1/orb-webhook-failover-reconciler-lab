# Post-failover webhook ↔ invoice-state reconciler lab for Orb

Independent engineering lab by Amy Villa. **Not affiliated with or endorsed by Orb.** It cites public issues and status updates by link; the reporters and maintainers did that work, and this repository does not claim to have discovered any of it. The goal is the fix side: reconciliation, safe repair and regression tests.

> **This is a model, not Orb's product.** The code here re-creates the failure path *as it is described in the public sources below*, plus a read-only reconciler and a guarded alternative. Nothing in this repository was run against Orb's code, service, API or infrastructure. Numbers below are measurements of this model, not of Orb.

## The problem (public sources, checked 27 Nov 2026)

| What the source describes | Source | Date (UTC) | Status on 27 Nov 2026 |
|---|---|---|---|
| Status incident 'Asynchronous job delays': a database failover around 09:15 UTC backlogged async jobs affecting invoice status updates and webhooks; API and ingestion unaffected; resolved 12:48 UTC | [link](https://status.withorb.com/incidents/jq53lbp7ty25) | 2026-11-23 | RESOLVED |

A database failover backlogged the async pipeline that drives invoice status updates and webhooks for about 3.5 hours (09:15 to 12:48 UTC, 23 Nov). Orb reports a delay, not data loss.

## What this lab models
An assumption-driven model of an async job pipeline with a failover: jobs in flight at failover are re-run when their acknowledgement was lost (at-least-once), with or without a per-transition dedupe key. A read-only reconciler checks transitions against webhooks; an approval-bound plan re-sends missing ones.

Approach, in three parts (the same pattern as the [Inngest Run Integrity Auditor](https://github.com/Amyvdev1/inngest-run-integrity-audit)):
1. **Reproduce** the described failure deterministically (seeded, no network beyond 127.0.0.1).
2. **Reconcile** read-only: compare what was accepted or promised with what actually happened, and sort every item into named buckets.
3. **Repair safely** where it applies: a deduplicated plan pinned to a SHA-256 digest, approved by someone other than the proposer, with an expiry, and idempotent when applied again.

## Run it
Requirements: Python 3.10 or newer. Standard library only; nothing to install. No credentials, accounts or containers.

```bash
python3 -m unittest -v && python3 run_lab.py
```
Outputs land in `results/` (`test-output.txt`, `run-output.txt`, `measurements.json`). The committed copies are from the run on 27 Nov 2026.

## Measured results (this model, 27 Nov 2026)
- 9/9 tests pass (1 negative: no failover gives no findings; plus 5 approval negative tests).
- 5,000 invoices (8,479 transitions), 10-minute in-flight window, 30% acknowledgement loss (assumed): at-least-once re-runs sent 410 duplicate webhooks; with a per-transition key, 0 duplicates and 8,479 exactly once.
- 12 webhooks removed to simulate loss: the reconciler found 12; the approval-bound plan applied 3 times left 0 missing and 0 duplicates.

## Tests, including negative tests
9 tests in total. Negative tests (things that must **not** be flagged, or must be refused):
- `test_approval.py`: test_self_approval_refused
- `test_approval.py`: test_tampered_plan_refused
- `test_approval.py`: test_expired_approval_refused
- `test_approval.py`: test_reapply_is_noop
- `test_lab.py`: test_negative_no_failover_no_findings

## NOT TESTED
- Not run against Orb. The incident reported delay only; the duplicate counts come entirely from the assumed 30% acknowledgement-loss rate and are not a claim about Orb.
- Not run against Orb's product, staging or production in any form.

## Related work
- [Inngest Run Integrity Auditor](https://github.com/Amyvdev1/inngest-run-integrity-audit): the same reconcile-and-safe-replay pattern, measured against a real self-hosted Inngest server ([case study](https://amy-villa-signal-gallery.vercel.app/projects/inngest-run-integrity-audit)).

## License
MIT. See `LICENSE`.
