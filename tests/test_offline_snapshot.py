import unittest
from scripts.offline_snapshot import fit_snapshot, plain_encode


class OfflineSnapshotTests(unittest.TestCase):
    def test_full_when_it_fits(self):
        source = {"schema": 1, "token": "token", "trades": {"rows": []}}
        view, payload = fit_snapshot(source, 1000)
        self.assertEqual(view, source)
        self.assertEqual(payload, plain_encode(source))

    def test_cut_preserves_whole_timestamp_groups_and_archive(self):
        rows = [{"time": 100 - i // 2, "wallet": str(i), "tx": str(i) * 64}
                for i in range(20)]
        source = {"trades": {"since": 1, "asOf": 100, "rows": rows},
                  "holders": {"holders": [{"wallet": "holder"}]},
                  "identity": {"asOf": 100, "byWallet": {"holder": {}, "unused": {"name": "x" * 2000}}}}
        original = plain_encode(source)
        view, payload = fit_snapshot(source, 1200)
        self.assertLessEqual(len(payload.encode()), 1200)
        self.assertEqual(plain_encode(source), original)
        self.assertEqual(view["trades"]["rows"], [r for r in rows if r["time"] >= view["trades"]["since"]])
        self.assertIn("holder", view["identity"]["byWallet"])
        self.assertNotIn("unused", view["identity"]["byWallet"])
        self.assertTrue(view["offlinePreview"])
