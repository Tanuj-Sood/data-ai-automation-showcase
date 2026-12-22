#!/usr/bin/env python3
"""Extract structured JSON from invoice text, with reconciliation checks.

Works fully offline with a rule-based extractor (regex + validation).
An LLM can be plugged in behind the same interface for messier layouts —
see ``LLMExtractor``. No API keys are needed or stored here, and nothing
is sent anywhere by this demo.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Protocol

MONEY = r"[-+]?[\d,]+\.\d{2}"
ITEM_RE = re.compile(
    rf"^(?P<desc>.+?)\s+(?P<qty>\d+(?:\.\d+)?)\s*x\s*(?P<unit>{MONEY})\s*=\s*(?P<amount>{MONEY})\s*$",
    re.MULTILINE,
)


def _money(s: str) -> float:
    return round(float(s.replace(",", "")), 2)


def _field(text: str, *labels: str) -> str | None:
    for label in labels:
        m = re.search(rf"^\s*{label}\s*[:#]?\s*(.+)", text, re.IGNORECASE | re.MULTILINE)
        if m:
            return m.group(1).strip()
    return None


def _money_field(text: str, *labels: str) -> float | None:
    raw = _field(text, *labels)
    if raw is None:
        return None
    m = re.search(MONEY, raw)
    return _money(m.group()) if m else None


class InvoiceExtractor(Protocol):
    """Any extractor (rules or LLM) returns the same dict shape."""

    def extract(self, text: str) -> dict: ...


class RuleBasedExtractor:
    """Deterministic extractor for text-layer invoices. Offline, free."""

    def extract(self, text: str) -> dict:
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        items = [
            {
                "description": m.group("desc").strip(),
                "quantity": float(m.group("qty")),
                "unit_price": _money(m.group("unit")),
                "amount": _money(m.group("amount")),
            }
            for m in ITEM_RE.finditer(text)
        ]
        data = {
            "vendor": lines[0] if lines else None,
            "invoice_number": _field(text, r"Invoice\s*(?:No\.?|Number|#)"),
            "invoice_date": _field(text, r"Invoice\s*Date", r"Date"),
            "due_date": _field(text, r"Due\s*Date"),
            "currency": "INR" if ("₹" in text or "INR" in text) else
                        ("USD" if "$" in text else None),
            "line_items": items,
            "subtotal": _money_field(text, r"Subtotal"),
            "tax": _money_field(text, r"(?:GST|VAT|Tax)(?:\s*\(.*?\))?"),
            "total": _money_field(text, r"(?:Grand\s*)?Total(?:\s*Due)?"),
        }
        data["validation"] = validate(data)
        return data


class LLMExtractor:
    """Pluggable adapter for an LLM backend (not wired up in this demo).

    In production this would send the invoice text to a model with a JSON
    schema, then run the *same* ``validate()`` reconciliation below before
    trusting the result — the model proposes, arithmetic disposes.
    """

    def __init__(self, client=None, model: str = ""):
        self.client, self.model = client, model

    def extract(self, text: str) -> dict:
        raise NotImplementedError(
            "Provide an LLM client to enable this adapter; "
            "RuleBasedExtractor works offline with no keys."
        )


def validate(data: dict, tol: float = 0.02) -> dict:
    """Reconciliation checks a finance team would actually run."""
    checks: dict[str, bool] = {}
    items = data.get("line_items") or []
    if items:
        checks["line_items_sum_to_subtotal"] = (
            data.get("subtotal") is not None
            and abs(sum(i["amount"] for i in items) - data["subtotal"]) <= tol
        )
        checks["each_line_qty_x_unit"] = all(
            abs(i["quantity"] * i["unit_price"] - i["amount"]) <= tol for i in items
        )
    if None not in (data.get("subtotal"), data.get("tax"), data.get("total")):
        checks["subtotal_plus_tax_equals_total"] = (
            abs(data["subtotal"] + data["tax"] - data["total"]) <= tol
        )
    checks["has_invoice_number"] = bool(data.get("invoice_number"))
    return {"passed": all(checks.values()) if checks else False, "checks": checks}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path, help="invoice .txt (text layer extracted from PDF)")
    args = p.parse_args(argv)
    result = RuleBasedExtractor().extract(args.input.read_text(encoding="utf-8"))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["validation"]["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
