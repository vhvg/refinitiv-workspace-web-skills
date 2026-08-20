#!/usr/bin/env python3
"""Validate a native Refinitiv/LSEG earnings-call transcript PDF."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path


def normalize(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip().casefold()


def date_variants(value: str) -> list[str]:
    try:
        parts = [int(part) for part in value.split("-")]
        parsed = date(*parts)
    except (TypeError, ValueError):
        return [normalize(value)]
    month = parsed.strftime("%B")
    return [
        normalize(f"{month} {parsed.day}, {parsed.year}"),
        normalize(f"{month} {parsed.day:02d}, {parsed.year}"),
        normalize(f"{parsed.year}-{parsed.month:02d}-{parsed.day:02d}"),
        normalize(f"{parsed.year}年{parsed.month}月{parsed.day}日"),
    ]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def company_matches(expected: str, normalized_text: str) -> bool:
    normalized_expected = normalize(expected)
    variants = {normalized_expected}
    without_suffix = re.sub(
        r"\b(incorporated|corporation|company|limited|inc|corp|co|ltd|ag|plc)\b",
        "",
        normalized_expected,
    )
    variants.add(normalize(without_suffix))
    return any(variant and variant in normalized_text for variant in variants)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--company", default=None)
    parser.add_argument("--period", default=None)
    parser.add_argument("--event-date", default=None, help="YYYY-MM-DD")
    parser.add_argument("--min-pages", type=int, default=1)
    args = parser.parse_args()

    result: dict[str, object] = {
        "path": str(args.pdf.resolve()),
        "exists": args.pdf.is_file(),
        "bytes": args.pdf.stat().st_size if args.pdf.is_file() else 0,
        "pages": 0,
        "metadata": {},
        "checks": {},
        "sha256": None,
        "ok": False,
        "error": None,
    }

    if not args.pdf.is_file():
        result["error"] = "file_not_found"
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1

    if args.pdf.stat().st_size == 0:
        result["error"] = "empty_file"
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1

    result["sha256"] = sha256(args.pdf)
    try:
        from pypdf import PdfReader

        reader = PdfReader(str(args.pdf))
        result["pages"] = len(reader.pages)
        result["metadata"] = {
            key.lstrip("/"): str(value)
            for key, value in (reader.metadata or {}).items()
            if value is not None
        }
        sample = "\n".join((page.extract_text() or "") for page in reader.pages[:3])
    except Exception as exc:  # pragma: no cover - reports environment/PDF errors
        result["error"] = f"pdf_read_error: {exc}"
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1

    normalized = normalize(sample)
    checks: dict[str, bool] = {
        "pdf_type": args.pdf.read_bytes()[:5] == b"%PDF-",
        "min_pages": int(result["pages"]) >= args.min_pages,
        "has_text": len(sample.strip()) >= 500,
        "has_lseg_marker": "lseg streetevents" in normalized,
        "has_edited_transcript_marker": "edited transcript" in normalized,
        "has_earnings_call_marker": "earnings call" in normalized,
    }
    if args.company:
        checks["company_match"] = company_matches(args.company, normalized)
    if args.period:
        checks["period_match"] = normalize(args.period) in normalized
    if args.event_date:
        checks["event_date_match"] = any(
            variant in normalized for variant in date_variants(args.event_date)
        )

    result["checks"] = checks
    result["ok"] = all(checks.values())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
