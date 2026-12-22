# Messy Data Pipeline

**Problem:** Business exports (CRM, POS, spreadsheets) arrive with duplicate rows,
missing fields, mixed date formats and currency symbols baked into numbers.
Loading them as-is corrupts every downstream report.

**What it does:** A stdlib-only Python ETL that ingests a messy sales CSV,
validates and normalises each row, deduplicates by `order_id`, writes a clean
CSV, and produces a JSON data-quality report. Bad rows are **quarantined with
reasons**, never silently dropped — the same pattern used in production
pipelines (quarantine tables, row-count reconciliation).

## Architecture

```
messy_sales.csv ─> parse/normalise ─> validate ─> dedupe ─> clean.csv
                                      │                     quality-report.json
                                      └─> quarantine (with reasons)
```

- Amounts: `₹1,250.50`, `$99`, `(500)` (negative) → `1250.50`, `99.00`, `-500.00`
- Dates: `2026-01-05`, `06/01/2026`, `10 Jan 2026` → ISO `yyyy-mm-dd`
- Names title-cased, emails lower-cased and sanity-checked, statuses normalised

## Run

```bash
python3 pipeline.py data/messy_sales.csv -o clean.csv -r quality-report.json
# input=12 clean=6 quarantined=6 total_inr=...
```

## Sample output (quality report, abridged)

```json
{"input_rows": 12, "clean_rows": 6, "quarantined_rows": 6,
 "issues": {"duplicate order_id": 1, "missing customer": 1, "bad email": 1,
            "bad date": 1, "missing amount": 1, "bad amount": 1}}
```

## Skills demonstrated

ETL design · data validation & quarantine patterns · Python (stdlib) ·
defensive parsing · data-quality reporting. Scales to PySpark/Airflow for
production volumes; the validation logic stays the same.

**Client mapping:** "Clean and automate our messy Excel/CSV data feed."
