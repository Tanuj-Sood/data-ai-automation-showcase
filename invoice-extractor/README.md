# Invoice Extractor

**Problem:** Finance teams retype invoice PDFs into Excel/ERP by hand — slow,
error-prone, and impossible to audit.

**What it does:** Parses invoice text (the text layer you'd extract from a PDF)
into structured JSON — vendor, invoice number, dates, currency, line items,
subtotal, tax, total — then runs **reconciliation checks**: line items must sum
to the subtotal, qty × unit price must equal each line amount, and
subtotal + tax must equal the total. If the arithmetic doesn't reconcile, the
output says so instead of silently passing bad data downstream.

## Honest design note

The default extractor is **rule-based and fully offline** — no API keys, nothing
sent anywhere. For messier layouts, an LLM backend plugs in behind the same
`InvoiceExtractor` interface (`LLMExtractor` stub included), and its output goes
through the *same* validation before being trusted: the model proposes,
arithmetic disposes.

## Run

```bash
python3 extractor.py data/sample_invoice.txt
```

## Sample output (abridged)

```json
{"vendor": "Nimbus Cloud Services Pvt Ltd", "invoice_number": "INV-2026-0042",
 "currency": "INR", "subtotal": 6499.0, "tax": 1169.82, "total": 7668.82,
 "validation": {"passed": true, "checks": {
   "line_items_sum_to_subtotal": true, "each_line_qty_x_unit": true,
   "subtotal_plus_tax_equals_total": true, "has_invoice_number": true}}}
```

Exit code is non-zero when validation fails, so it drops into a pipeline/cron.

## Skills demonstrated

Document automation · structured extraction · financial reconciliation logic ·
pluggable AI architecture (rules today, LLM-ready) · Python (stdlib).

**Client mapping:** "Automate invoice/document data entry into our system."
