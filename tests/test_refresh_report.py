import unittest
from scripts.refresh_report import classify


class RefreshReportTests(unittest.TestCase):
    def test_optional_failure_is_visible_but_not_critical(self):
        data = {"updated": 100, "holders": {"asOf": 100}, "trades": {"asOf": 100}, "errors": ["burns"]}
        self.assertEqual(classify(data), ([], ["burns"]))

    def test_core_missing_stale_and_unknown_fail(self):
        data = {"updated": 8000, "trades": {"asOf": 100}, "errors": ["unexpected"]}
        self.assertEqual(classify(data), (["holders", "trades", "unexpected"], []))
