# Bilingual Terminology Checker

Local terminology QA for aligned Chinese-to-English technical translations. Find missing preferred terms and inconsistent known alternatives using a project-specific glossary.

**Current scope:** initial public prototype, v0.2 development; no verified external adoption or translation accuracy benchmark.

## Try it

Python 3.9+; no third-party dependencies, model API or network. Download/clone and run:

```bash
python check_terms.py --self-test
python check_terms.py example_glossary.csv example_segments.csv
```

The synthetic example contains four aligned segments. Segments 2 and 4 deliberately use nonpreferred terminology; the report flags two segments and exits with status 1 to support QA pipelines.

Glossary CSV columns: `zh,preferred,alternatives` (alternative translations are separated by pipes, and the column is optional).

```csv
zh,preferred,alternatives
控制计划,control plan,control scheme|control program
根因分析,root cause analysis,cause analysis
```

Aligned segment CSV columns: `id,zh,en`, with unique nonempty IDs; quote CSV fields containing commas. UTF-8 with or without BOM is supported.

## Matching behavior

- Unicode NFKC normalization and case-folding.
- Word boundaries for English/ASCII glossary terms to avoid embedded substring hits.
- Suppresses shorter alternative phrases occurring only inside the preferred phrase; still reports a separately occurring alternative.
- Rejects duplicate glossary source terms and segment IDs.

## Repository map

| File | Purpose |
|---|---|
| check_terms.py | Local scanner and JSON report |
| test_terms.py | Unit and fixture tests |
| example_glossary.csv | Fictional example terminology |
| example_segments.csv | Four fictional aligned segments |
| CONTRIBUTING.md | Contribution and maintenance process |
| CHANGELOG.md | Version changes |

## Limitations

Literal matching may miss inflections, synonyms, nonliteral translations or context-sensitive word choice. It cannot align documents or determine overall translation quality. Review findings manually and never commit customer documents, private terminology or credentials.

## Next steps

Add practical reporting and configurable term matching modes, document alignment ingestion, and build an authorized synthetic regression corpus. Contributions are welcome.

## 中文简介

本地检查中英对照技术文档的术语一致性，支持自定义术语表、首选译法及替代译法，逐段输出缺失与不一致提示。该工具是辅助校对工具，不代替翻译专家。

## Portable, record-preserving glossary handoff (experimental)

The independent `handoff.py` helper demonstrates how an authorized public glossary can be packaged as numbered, bounded JSONL text chunks for another tool that cannot access the original file. Records are never split or silently truncated; an oversized record is reported. Chunk markers are outside the JSONL payload.

```bash
python handoff.py example_glossary.csv --max-chars 300
python -m unittest discover -v
```

The example is synthetic and not derived from any employer's private terminology database. Review authorization and redact sensitive terms before sharing any actual dataset.
