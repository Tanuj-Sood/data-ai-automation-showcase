#!/usr/bin/env python3
"""Clean a messy sales CSV and emit a data-quality report.

Stdlib-only ETL demo: ingest -> validate -> normalise -> dedupe -> load.
Handles duplicate rows, nulls, mixed date formats and mixed currency
formats (₹ / $ / commas / parentheses-negatives). Bad rows are quarantined
with reasons instead of silently dropped.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y", "%d %b %Y")
REQUIRED = ("order_id", "customer", "order_date", "amount")
OUTPUT_FIELDS = ["order_id", "customer", "email", "order_date", "amount_inr", "status"]


def parse_amount(raw: str) -> float:
    """Parse '₹1,250.50', '$99', '(500)' (negative) -> float."""
    s = (raw or "").strip()
    if not s:
        raise ValueError("missing amount")
    negative = s.startswith("(") and s.endswith(")")
    s = re.sub(r"[₹$€,\s()]", "", s)
    value = float(s)  # raises ValueError on garbage
    return -value if negative else value


def parse_date(raw: str) -> str:
    """Parse several common date formats -> ISO yyyy-mm-dd."""
    s = (raw or "").strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            continue
    raise ValueError(f"unrecognised date: {raw!r}")


def clean_rows(rows: list[dict]) -> tuple[list[dict], list[dict], Counter]:
    """Return (clean, quarantined, issue_counter)."""
    clean, quarantined, issues = [], [], Counter()
    seen: set[str] = set()
    for i, row in enumerate(rows, start=2):  # line 1 is the header
        row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
        reasons = []
        for field in REQUIRED:
            if not row.get(field):
                reasons.append(f"missing {field}")
        amount = date = None
        if row.get("amount"):
            try:
                amount = parse_amount(row["amount"])
            except ValueError:
                reasons.append("bad amount")
        if row.get("order_date"):
            try:
                date = parse_date(row["order_date"])
            except ValueError:
                reasons.append("bad date")
        email = row.get("email", "").lower()
        if email and "@" not in email:
            reasons.append("bad email")
        if reasons:
            issues.update(reasons)
            quarantined.append({"line": i, "reasons": reasons, "row": row})
            continue
        if row["order_id"] in seen:
            issues["duplicate order_id"] += 1
            quarantined.append({"line": i, "reasons": ["duplicate order_id"], "row": row})
            continue
        seen.add(row["order_id"])
        clean.append({
            "order_id": row["order_id"],
            "customer": " ".join(row["customer"].split()).title(),
            "email": email,
            "order_date": date,
            "amount_inr": f"{amount:.2f}",
            "status": (row.get("status") or "unknown").lower(),
        })
    clean.sort(key=lambda r: (r["order_date"], r["order_id"]))
    return clean, quarantined, issues


def run(input_path: Path, output_path: Path, report_path: Path) -> dict:
    with input_path.open(newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    clean, quarantined, issues = clean_rows(rows)
    with output_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(clean)
    total = round(sum(float(r["amount_inr"]) for r in clean), 2)
    report = {
        "input_rows": len(rows),
        "clean_rows": len(clean),
        "quarantined_rows": len(quarantined),
        "issues": dict(issues.most_common()),
        "clean_total_amount_inr": total,
        "quarantined": quarantined,
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("-o", "--output", type=Path, default=Path("clean.csv"))
    p.add_argument("-r", "--report", type=Path, default=Path("quality-report.json"))
    args = p.parse_args(argv)
    report = run(args.input, args.output, args.report)
    print(f"input={report['input_rows']} clean={report['clean_rows']} "
          f"quarantined={report['quarantined_rows']} total_inr={report['clean_total_amount_inr']}")
    print(f"issues: {report['issues']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
