from collections import Counter


def reconcile(transitions, webhooks):
    c = Counter(w["key"] for w in webhooks)
    out = {"W_missing": [], "W_duplicate": [], "ok": 0}
    for tr in transitions:
        k = f'{tr["invoice"]}:{tr["to"]}'
        if c[k] == 0: out["W_missing"].append(k)
        elif c[k] > 1: out["W_duplicate"].append(k)
        else: out["ok"] += 1
    return out
