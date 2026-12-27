# Retail Sales ETL Pipeline

A modular Python ETL pipeline for UK retail store sales transactions. It supports incremental ingestion, data cleaning and validation, strict master-data referential integrity, `Decimal` (`ROUND_HALF_UP`) financial calculations, atomic CSV/report generation, rejected-record auditing, and run-level execution logging.

---

## Business Requirement & Task Coverage

A retail company operates multiple stores across the UK and generates daily sales transaction CSV files containing customer details, product information, quantities, prices, discounts, and payment methods.

| # | Task | Implementation |
| :- | :--- | :--- |
| 1 | Maintain pipeline execution logs (Start) | `index.py` creates a run entry (`run_id`, `start_time`, `status: "RUNNING"`) in `output/pipeline_runs.json` before processing. |
| 2 | Support incremental processing (Select) | `dedup.py` + `output/processed_transactions.json` skip already-processed `transaction_id` values. |
| 3 | Extract data from multiple CSV files | `sales_extract.py` reads matching `sales*.csv` files with source metadata. |
| 4 | Clean and standardise incoming data | `clean.py` trims whitespace, normalises casing/dates/payment values, and parses fields. |
| 5 | Identify and remove duplicate transactions | `dedup.py` separates unique rows from duplicate transactions. |
| 6 | Handle missing values and invalid records | `invalid.py` splits valid rows from malformed/out-of-range/incomplete records. |
| 7 | Store rejected records separately | `index.py` writes rejected rows (with `run_id`, `rejected_at`, and `reject_reason`) to `output/rejected_sales.csv` and appends to `output/rejected_sales_history.csv`. |
| 8 | Integrate customer, product and transaction datasets | `integrate.py` performs strict lookups against `customers.csv` and `products.csv`; unmatched rows (`T006`, `T008`) are routed to rejections rather than enriched. |
| 9 | Calculate revenue, discounts, VAT and final sales amounts | `metrics.py` computes `gross`, `discount_amount`, `net`, `vat`, and `total` using `Decimal` and `ROUND_HALF_UP` (`0.01`). |
| 10 | Generate store-wise, category-wise and daily sales reports, close log, update state | `reports.py` atomically writes `store_report.csv`, `category_report.csv`, and `sale_date_report.csv`; `index.py` closes `pipeline_runs.json` (`SUCCESS`/`FAILED`) and updates `processed_transactions.json` only for accepted rows. |

---

## Project Structure

```text
sales_etl_pipeline_24Dec26/
├── index.py                  # Orchestrator, state/log management, atomic CSV writers
├── sales_extract.py          # Multi-file sales CSV extractor
├── clean.py                  # Row-level cleaning & standardisation
├── dedup.py                  # Incremental & intra-batch deduplication
├── invalid.py                # Schema & domain validation
├── integrate.py              # Strict master lookup (customers & products)
├── metrics.py                # Decimal ROUND_HALF_UP financial calculations
├── reports.py                # Atomic store, category & sale_date reports
├── input/
│   ├── customers.csv
│   ├── products.csv
│   └── sales/                # Check sales_extract.py for exact subfolder path
│       └── sales_*.csv
└── output/
    ├── clean_sales.csv
    ├── rejected_sales.csv
    ├── rejected_sales_history.csv
    ├── store_report.csv
    ├── category_report.csv
    ├── sale_date_report.csv
    ├── processed_transactions.json
    └── pipeline_runs.json

    How to run the pipeline:

    python index.py