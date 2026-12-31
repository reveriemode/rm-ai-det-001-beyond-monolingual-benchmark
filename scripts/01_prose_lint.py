#!/usr/bin/env python3
"""Command-line prose-hygiene and CMI validator for JSONL passage files."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from dataclasses import asdict

from multilingual_detection.hygiene import check_batch_domain_caps, lint_document


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate JSONL prose hygiene and domain caps.")
    parser.add_argument("jsonl", type=pathlib.Path, help="Input JSONL file with 'text' field.")
    parser.add_argument("--min-words", type=int, default=240)
    parser.add_argument("--max-words", type=int, default=285)
    parser.add_argument("--expected-credits", type=int, default=3)
    parser.add_argument("--max-per-host", type=int, default=3)
    args = parser.parse_args()

    rows = [
        json.loads(ln)
        for ln in args.jsonl.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    failed: list[dict] = []
    for row in rows:
        res = lint_document(
            str(row.get("text") or ""),
            slice_id=str(row.get("slice_id") or ""),
            min_words=args.min_words,
            max_words=args.max_words,
            expected_credits=args.expected_credits,
            source_url=str(row.get("source_url") or ""),
        )
        if not res.ok:
            failed.append({"id": row.get("id"), "result": asdict(res)})

    caps_ok, cap_errors, _ = check_batch_domain_caps(rows, max_per_web_host=args.max_per_host)
    summary = {
        "total_docs": len(rows),
        "failed_docs": len(failed),
        "domain_caps_ok": caps_ok,
        "domain_cap_errors": cap_errors[:10],
        "sample_failures": failed[:5],
    }
    print(json.dumps(summary, indent=2))
    return 0 if (not failed and caps_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
