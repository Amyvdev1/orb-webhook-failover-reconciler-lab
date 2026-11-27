import json
from model import simulate
from reconcile import reconcile
from approval import build_plan, approve, apply, AppliedStore

res = {}
for dedupe in (False, True):
    tr, wh = simulate(5000, 1500, 600, 0.3, seed=923, dedupe=dedupe)
    r = reconcile(tr, wh)
    res["at_least_once" if not dedupe else "keyed_dedupe"] = {"transitions": len(tr), "webhooks": len(wh),
        "duplicate_webhooks": len(r["W_duplicate"]), "missing_webhooks": len(r["W_missing"]), "exactly_once": r["ok"]}
# Missing-path: drop 12 webhooks (lost before send) and re-send via an approval-bound plan.
tr, wh = simulate(5000, 1500, 600, 0.3, seed=923, dedupe=True)
lost = set(w["key"] for w in wh[100:112]); wh = [w for w in wh if w["key"] not in lost]
r = reconcile(tr, wh)
plan = build_plan([{"key": k} for k in r["W_missing"]], "alice", "orb-webhook-resend", now=0); ap = approve(plan, "bob", now=0)
store = AppliedStore()
for _ in range(3): apply(plan, ap, lambda it: wh.append({"key": it["key"], "t": 9999}), store, now=1)
after = reconcile(tr, wh)
res["resend_missing"] = {"missing_found": len(r["W_missing"]), "applies": 3, "missing_after": len(after["W_missing"]), "duplicates_after": len(after["W_duplicate"])}
json.dump(res, open("results/measurements.json", "w"), indent=2); print(json.dumps(res, indent=2))
