import unittest
from pathlib import Path
from check_terms import contains_term, check_segment, load_csv, scan

ROOT = Path(__file__).parent


class TermTests(unittest.TestCase):
    def setUp(self):
        self.glossary = [{"zh":"根因分析","preferred":"root cause analysis","alternatives":"cause analysis"}]

    def test_preferred_contains_alternative(self):
        self.assertEqual(check_segment({"zh":"根因分析","en":"Root cause analysis."}, self.glossary), [])

    def test_alternative_elsewhere(self):
        findings = check_segment({"zh":"根因分析","en":"Root cause analysis; cause analysis"}, self.glossary)
        self.assertFalse(findings[0]["missing"])
        self.assertEqual(findings[0]["alternatives_found"], ["cause analysis"])

    def test_missing_preferred(self):
        row = check_segment({"zh":"根因分析","en":"Cause analysis."}, self.glossary)[0]
        self.assertTrue(row["missing"])

    def test_unicode_boundary(self):
        self.assertTrue(contains_term("(ＣＰ)", "CP"))
        self.assertFalse(contains_term("SCPLAN", "CP"))

    def test_missing_optional_alternatives(self):
        self.assertEqual(check_segment({"zh":"根因分析","en":"Root cause analysis."},
            [{"zh":"根因分析","preferred":"root cause analysis","alternatives":None}]), [])

    def test_duplicate_glossary(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            scan(self.glossary*2, [])

    def test_fixture(self):
        report = scan(load_csv(ROOT/"example_glossary.csv", ["zh","preferred"]),
                      load_csv(ROOT/"example_segments.csv", ["id","zh","en"]))
        self.assertEqual(report["segments"], 4)
        self.assertEqual(report["flagged_segments"], 2)
        self.assertEqual({r["id"] for r in report["findings"]}, {"2","4"})


if __name__ == "__main__":
    unittest.main()
