import unittest
from model import simulate
from reconcile import reconcile


class OrbWebhooks(unittest.TestCase):
    def test_failover_rerun_duplicates_found(self):
        tr, wh = simulate(500, 1000, 600, 1.0, seed=1, dedupe=False)
        self.assertGreater(len(reconcile(tr, wh)["W_duplicate"]), 0)

    def test_keyed_dedupe_is_exactly_once(self):
        tr, wh = simulate(500, 1000, 600, 1.0, seed=1, dedupe=True)
        r = reconcile(tr, wh); self.assertEqual((r["W_duplicate"], r["W_missing"]), ([], []))

    def test_negative_no_failover_no_findings(self):
        tr, wh = simulate(500, 10**9, 600, 1.0, seed=2, dedupe=False)
        r = reconcile(tr, wh); self.assertEqual((r["W_duplicate"], r["W_missing"]), ([], []))

    def test_missing_webhook_flagged(self):
        r = reconcile([{"invoice": "a", "to": "paid", "t": 0}], [])
        self.assertEqual(r["W_missing"], ["a:paid"])


if __name__ == "__main__":
    unittest.main()
