# Bilingual Terminology Checker

An offline QA tool for technical Chinese-to-English translations. Compare aligned source/target segments with a project-specific glossary; identify missing preferred terms and known inconsistent alternatives.

**Status:** Initial prototype; no external adoption, translation accuracy benchmark or production readiness claimed.

## Quick start

Requires Python 3.9+ (standard library only).

    python check_terms.py --self-test

Save the following as glossary.csv:

    zh,preferred,alternatives
    控制计划,control plan,control scheme|control program
    根因分析,root cause analysis,cause analysis

Save the following as segments.csv:

    id,zh,en
    1,更新控制计划,Update the control plan.
    2,进行根因分析,Perform cause analysis.

Run:

    python check_terms.py glossary.csv segments.csv

The JSON report flags segment 2. Exit code 1 means at least one finding. The glossary accepts an optional pipe-separated alternatives field. CSV quoting is supported.

## Boundaries

Requires manually aligned segments. Literal matching with Unicode normalization is not a translation-quality verdict: inflections, overlapping glossary entries and context can produce misses or false positives. Review findings manually. No documents are sent to any service. Use only nonconfidential, authorized samples.

## Roadmap

- CSV fixture corpus and additional term matching modes.
- Import/export alignment workflows and reporting.
- Unit tests for edge cases and CI.

Contributions and reproducible issue reports are welcome. MIT license.

## 中文简介

本地检查中英对照技术文档术语一致性，支持自定义术语表、首选译法及替代译法，输出逐段缺失及不一致提示。属于辅助校对工具，不代替翻译专家。
