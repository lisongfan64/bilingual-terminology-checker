"""Offline Chinese-English terminology QA for aligned CSV segments (Python 3.9+)."""
import argparse
import csv
import json
import re
import sys
import unicodedata


def norm(text):
    return unicodedata.normalize("NFKC", text).casefold()


def spans(text, term):
    term = norm(term).strip()
    if not term:
        return []
    left = r"(?<![a-z0-9_])" if re.match(r"[a-z0-9_]", term[0]) else ""
    right = r"(?![a-z0-9_])" if re.match(r"[a-z0-9_]", term[-1]) else ""
    return [m.span() for m in re.finditer(left + re.escape(term) + right, norm(text))]


def contains_term(text, term):
    return bool(spans(text, term))


def check_segment(segment, glossary):
    findings = []
    for entry in glossary:
        source, preferred = entry["zh"].strip(), entry["preferred"].strip()
        if not source or not preferred:
            raise ValueError("glossary zh and preferred must not be blank")
        if norm(source) not in norm(segment["zh"]):
            continue
        preferred_spans = spans(segment["en"], preferred)
        alternatives = set()
        for item in (entry.get("alternatives") or "").split("|"):
            alt = item.strip()
            if not alt or norm(alt) == norm(preferred):
                continue
            # Avoid counting shorter alternative phrases inside a preferred term.
            if any(not any(p0 <= a0 and a1 <= p1 for p0,p1 in preferred_spans)
                   for a0,a1 in spans(segment["en"], alt)):
                alternatives.add(alt)
        if not preferred_spans or alternatives:
            findings.append({"id": segment.get("id"), "source": source, "preferred": preferred,
                             "missing": not bool(preferred_spans), "alternatives_found": sorted(alternatives)})
    return findings


def load_csv(path, required):
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not set(required).issubset(reader.fieldnames):
            raise ValueError(str(path) + ": required columns " + ", ".join(required))
        rows = list(reader)
        if any(None in row or any(row[k] is None for k in required) for row in rows):
            raise ValueError(str(path) + ": malformed CSV row")
        if not rows:
            raise ValueError(str(path) + ": no data rows")
        return rows


def scan(glossary, segments):
    keys = set()
    for row in glossary:
        key = norm(row["zh"]).strip()
        if not key or not row["preferred"].strip():
            raise ValueError("glossary zh and preferred must not be blank")
        if key in keys:
            raise ValueError("duplicate source term: " + row["zh"])
        keys.add(key)
    ids = set()
    findings = []
    for segment in segments:
        key = segment.get("id")
        if not key or not key.strip() or key in ids:
            raise ValueError("segment IDs must be present and unique")
        ids.add(key)
        findings.extend(check_segment(segment, glossary))
    return {"segments": len(segments), "glossary_terms": len(glossary),
            "flagged_segments": len({item["id"] for item in findings}),
            "finding_count": len(findings), "findings": findings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glossary", nargs="?")
    parser.add_argument("segments", nargs="?")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        import unittest
        return int(not unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromName("test_terms")).wasSuccessful())
    if not args.glossary or not args.segments:
        parser.error("provide both CSV files or --self-test")
    try:
        report = scan(load_csv(args.glossary, ["zh","preferred"]), load_csv(args.segments, ["id","zh","en"]))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(report["finding_count"]))


if __name__ == "__main__":
    sys.exit(main())
