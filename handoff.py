"""Deterministic, lossless record packing for shareable glossary handoffs."""
import csv
import json
from typing import List


def pack(rows: List[dict], max_chars: int = 3000) -> List[str]:
    """Pack whole glossary records into JSONL chunks with bounded character count.

    Caller must ensure the underlying terms are authorized for the destination.
    """
    if max_chars < 1:
        raise ValueError("max_chars must be positive")
    chunks, current = [], ""
    for row in rows:
        line = json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n"
        if len(line) > max_chars:
            raise ValueError("one record exceeds the chunk limit")
        if current and len(current) + len(line) > max_chars:
            chunks.append(current)
            current = ""
        current += line
    if current:
        chunks.append(current)
    return chunks


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glossary")
    parser.add_argument("--max-chars", type=int, default=3000)
    args = parser.parse_args()
    with open(args.glossary, encoding="utf-8-sig", newline="") as f:
        chunks = pack(list(csv.DictReader(f)), args.max_chars)
    for index, chunk in enumerate(chunks, 1):
        print(f"--- chunk {index}/{len(chunks)} ---\n{chunk}--- end {index} ---")
