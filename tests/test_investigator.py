import unittest
from src.investigator import investigate, summarize, make_report

SAMPLE = [
    {"timestamp":"2026-01-01T00:00:01Z","level":"INFO","service":"api","request_id":"r1","message":"started"},
    {"timestamp":"2026-01-01T00:00:02Z","level":"ERROR","service":"db","request_id":"r1","message":"timeout"},
    {"timestamp":"2026-01-01T00:00:03Z","level":"INFO","service":"api","request_id":"r2","message":"success"},
]

class InvestigatorTests(unittest.TestCase):
    def test_summary(self):
        s = summarize(SAMPLE)
        self.assertEqual(s["total"], 3)
        self.assertEqual(len(s["errors"]), 1)

    def test_correlates_request_id(self):
        self.assertEqual(len(investigate(SAMPLE, request_id="r1")), 2)

    def test_text_search_case_insensitive(self):
        self.assertEqual(len(investigate(SAMPLE, contains="TIMEOUT")), 1)

    def test_report_contains_timeline_and_evidence(self):
        report = make_report(SAMPLE, request_id="r1")
        self.assertIn("## Timeline", report)
        self.assertIn("## Evidências", report)
        self.assertIn("timeout", report)

if __name__ == "__main__":
    unittest.main()
