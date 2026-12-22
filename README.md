# Data + AI Automation — Showcase

Hi, I'm **Tanuj Sood**, a Data Engineer working with Apache Spark (Scala & PySpark),
Python, SQL, Hive/Hadoop, Azure, Airflow and Elasticsearch, with experience building
large-scale pipelines in the banking/fraud-detection domain.

This repo contains three small, runnable, fully tested demos of the work I offer
freelance clients. Everything uses **synthetic data** and the **Python standard
library only** — clone and run, no installs, no API keys.

| Project | Client problem it solves | Service |
|---|---|---|
| [messy-data-pipeline](messy-data-pipeline/) | "Our CSV/Excel exports are full of dupes, nulls and broken dates." | ETL pipelines, data cleaning & validation |
| [invoice-extractor](invoice-extractor/) | "Someone retypes invoices into Excel by hand." | AI document automation, structured extraction |
| [doc-qa-assistant](doc-qa-assistant/) | "Answers are buried in our policy PDFs/docs." | Document Q&A / RAG-style retrieval with citations |

## How to run

```bash
cd messy-data-pipeline && python3 pipeline.py data/messy_sales.csv
cd invoice-extractor  && python3 extractor.py data/sample_invoice.txt
cd doc-qa-assistant   && python3 qa.py "How many days do I have to request a refund?"
```

## Tests

```bash
for d in messy-data-pipeline invoice-extractor doc-qa-assistant; do
  (cd $d && python3 -m unittest discover -s tests -v)
done
```

## Tech stack

Python · PySpark / Apache Spark · Scala · SQL · Apache Airflow · Microsoft Azure ·
Hive/Hadoop · Elasticsearch · ETL/ELT design · data-quality validation ·
LLM automation (document extraction, RAG)

## Contact

Available for freelance data-engineering and AI-automation projects.
<!-- TODO: add Upwork profile link -->
