"""Model of an async job pipeline that drives invoice status updates and webhooks, with a database
failover in the middle (Orb's public incident 'Asynchronous job delays', 23 Nov 2026, says a failover
around 09:15 UTC backlogged async jobs affecting invoice status updates and webhooks). Not Orb code.
The incident text reports delay, not loss or duplication. This model asks the next question: after a
failover and backlog drain, can you PROVE every invoice transition produced exactly one webhook?
Jobs in flight at failover are re-run (at-least-once), and a fraction of acknowledgements written to the
old primary are lost, which is the usual failure mode of async replication."""
import random


def simulate(n_invoices, failover_at, inflight_window_s, ack_loss_rate, seed, dedupe):
    rng = random.Random(seed)
    transitions, webhooks, sent_keys = [], [], set()
    for i in range(n_invoices):
        t = rng.uniform(0, 3600)
        transitions.append({"invoice": f"in_{i:05d}", "to": "issued", "t": t})
        if rng.random() < 0.7:
            transitions.append({"invoice": f"in_{i:05d}", "to": "paid", "t": t + rng.uniform(60, 1800)})
    for tr in sorted(transitions, key=lambda x: x["t"]):
        key = f'{tr["invoice"]}:{tr["to"]}'
        inflight = failover_at <= tr["t"] < failover_at + inflight_window_s
        attempts = 1
        if inflight and rng.random() < ack_loss_rate:
            attempts = 2                         # ack lost with the old primary -> job re-runs after failover
        for _ in range(attempts):
            if dedupe and key in sent_keys:
                continue
            webhooks.append({"key": key, "t": max(tr["t"], failover_at + inflight_window_s) if inflight else tr["t"]})
            sent_keys.add(key)
    return transitions, webhooks
