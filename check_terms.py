#!/usr/bin/env python3
"""Check aligned Chinese/English segments against a terminology glossary.
Glossary CSV headers: zh,preferred,alternatives (pipe-separated, optional).
Segments CSV headers: id,zh,en. Files must be UTF-8 (BOM accepted).
No network calls or third-party dependencies.
"""
import argparse
import csv
import json
import re
import sys
import unicodedata
import unittest


def norm(text):
    return unicodedata.normalize("NFKC", text).casefold()


def contains_term(text, term):
    # Bound ASCII letters/digits/underscore to avoid matching within words.
    term = norm(term).strip()
    if not term:
        return False
    left = r"(?<![a-z0-9_])" if re.match(r"[a-z0-9_]", term[0]) else ""
    right = r"(?![a-z0-9_])" if re.match(r"[a-z0-9_]", term[-1]) else ""
    return re.search(left + re.escape(term) + right, norm(text)) is not None


def check_segment(segment, glossary):
    findings = []
    for entry in glossary:
        source, preferred = entry["zh"].strip(), entry["preferred"].strip()
        if not source or not preferred:
            raise ValueError("glossary zh and preferred must not be blank")
        if norm(source) not in norm(segment["zh"]):
            continue
        present = contains_term(segment["en"], preferred)
        alternatives = sorted({a.strip() for a in entry.get("alternatives", "").split("|")
                               if a.strip() and norm(a.strip()) != norm(preferred)
                               and contains_term(segment["en"], a)})
        if not present or alternatives:
            findings.append({"id": segment.get("id"), "source": source,
                             "preferred": preferred, "missing": not present,
                             "alternatives_found": alternatives})
    return findings


def load_csv(path, required):
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not set(required).issubset(reader.fieldnames):
            raise ValueError(path + ": required columns " + ", ".join(required))
        rows = list(reader)
        if any(None in r or any(r[k] is None for k in required) for r in rows):
            raise ValueError(path + ": malformed CSV row")
        return rows


def scan(glossary, segments):
    findings = [item for segment in segments for item in check_segment(segment, glossary)]
    return {"segments": len(segments), "glossary_terms": len(glossary),
            "findings": findings, "finding_count": len(findings)}


class Tests(unittest.TestCase):
    def setUp(self):
        self.glossary = [{"zh":"控制计划", "preferred":"control plan", "alternatives":"control scheme"}]

    def test_correct(self):
        self.assertEqual(check_segment({"zh":"更新控制计划", "en":"Update the Control Plan."}, self.glossary), [])

    def test_alternative(self):
        row = check_segment({"zh":"控制计划", "en":"Control scheme"}, self.glossary)[0]
        self.assertTrue(row["missing"])
        self.assertEqual(row["alternatives_found"], ["control scheme"])

    def test_boundary(self):
        self.assertFalse(contains_term("SCPLAN", "CP"))
        self.assertTrue(contains_term("(ＣＰ)", "CP"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glossary", nargs="?")
    parser.add_argument("segments", nargs="?")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return 0 if unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful() else 1
    if not args.glossary or not args.segments:
        parser.error("provide both CSV files or --self-test")
    try:
        glossary = load_csv(args.glossary, ["zh", "preferred"])
        segments = load_csv(args.segments, ["id", "zh", "en"])
        report = scan(glossary, segments)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(report["finding_count"]))


if __name__ == "__main__":
    sys.exit(main())
