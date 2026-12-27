import csv
import json
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from clean import clean_row
from dedup import deduplicate_rows
from integrate import integrate_sales
from invalid import validate_rows
from metrics import calculate_financials
from reports import generate_sales_reports
from sales_extract import extract_sales_csvs

BASE_DIR = Path(__file__).resolve().parent
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"

CUSTOMERS_FILE = INPUT_DIR / "customers.csv"
PRODUCTS_FILE = INPUT_DIR / "products.csv"

CLEAN_SALES_FILE = OUTPUT_DIR / "clean_sales.csv"
REJECTED_FILE = OUTPUT_DIR / "rejected_sales.csv"
REJECTED_HISTORY_FILE = OUTPUT_DIR / "rejected_sales_history.csv"
STATE_FILE = OUTPUT_DIR / "processed_transactions.json"
LOG_FILE = OUTPUT_DIR / "pipeline_runs.json"

VAT_RATE = Decimal("0.20")

CLEAN_SALES_FIELDS = [
    "transaction_id",
    "customer",
    "product",
    "category",
    "quantity",
    "store",
    "sale_date",
    "payment",
    "gross",
    "net",
    "vat",
    "total",
]


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def load_processed_ids():
    if not STATE_FILE.exists():
        return set()
    with STATE_FILE.open("r", encoding="utf-8") as f:
        return set(json.load(f))


def save_processed_ids(processed_ids):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with STATE_FILE.open("w", encoding="utf-8") as f:
        json.dump(sorted(processed_ids), f, indent=2)


def load_logs():
    if not LOG_FILE.exists():
        return []
    with LOG_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_logs(logs):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("w", encoding="utf-8") as f:
        json.dump(logs, f, indent=2)


def prepare_rejected_rows(rows, run_id, rejected_at):
    prepared = []
    for row in rows:
        prepared.append({
            "run_id": run_id,
            "rejected_at": rejected_at,
            **row,
            "reject_reason": row.get("reject_reason", ""),
        })
    return prepared


def save_rows_csv(rows, out_path, fieldnames=None, append=False):
    if not rows:
        return
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    cols = fieldnames or list(dict.fromkeys(k for row in rows for k in row.keys()))

    file_exists = out_path.exists() and out_path.stat().st_size > 0
    mode = "a" if append else "w"
    temp = out_path.with_suffix(".tmp") if not append else None

    target = temp or out_path
    with target.open(mode, encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        if not (append and file_exists):
            writer.writeheader()
        writer.writerows(rows)

    if temp:
        temp.replace(out_path)


def main():
    run_id = str(uuid.uuid4())[:8]
    start_time = now_iso()

    run_record = {
        "run_id": run_id,
        "start_time": start_time,
        "end_time": None,
        "status": "RUNNING",
        "files_processed": 0,
        "new_rows": 0,
        "skipped_rows": 0,
        "rejected_rows": 0,
        "gross_revenue": "0.00",
        "discount_amount": "0.00",
        "net_after_discount": "0.00",
        "vat_amount": "0.00",
        "final_sales_total": "0.00",
        "reports_generated": {},
        "error": None,
    }
    logs = load_logs()
    logs.append(run_record)
    save_logs(logs)

    try:
        processed_ids = load_processed_ids()
        extracted_rows, files = extract_sales_csvs(pattern="sales_*.csv")
        run_record["files_processed"] = len(files)

        cleaned_rows = [clean_row(raw_row) for raw_row in extracted_rows]
        unique_rows, dup_rows = deduplicate_rows(cleaned_rows, processed_ids)
        valid_rows, invalid_rows = validate_rows(unique_rows)

        matched_rows, unmatched_rows, _ = integrate_sales(
            valid_rows=valid_rows,
            customers_path=CUSTOMERS_FILE,
            products_path=PRODUCTS_FILE,
            run_id=run_id,
        )

        all_rejected_raw = dup_rows + invalid_rows + unmatched_rows
        rejected_rows = prepare_rejected_rows(
            all_rejected_raw,
            run_id=run_id,
            rejected_at=now_iso(),
        )

        calculated_rows, financial_totals = calculate_financials(
            matched_rows,
            vat_rate=VAT_RATE,
        )

        save_rows_csv(calculated_rows, CLEAN_SALES_FILE, fieldnames=CLEAN_SALES_FIELDS)
        save_rows_csv(rejected_rows, REJECTED_FILE)
        save_rows_csv(rejected_rows, REJECTED_HISTORY_FILE, append=True)

        report_stats = generate_sales_reports(
            rows=calculated_rows,
            output_dir=OUTPUT_DIR,
        )

        for row in matched_rows:
            tx_id = (row.get("transaction_id") or "").strip()
            if tx_id:
                processed_ids.add(tx_id)
        save_processed_ids(processed_ids)

        run_record["end_time"] = now_iso()
        run_record["status"] = "SUCCESS"
        run_record["new_rows"] = len(calculated_rows)
        run_record["skipped_rows"] = len(dup_rows)
        run_record["rejected_rows"] = len(invalid_rows) + len(unmatched_rows)
        run_record["gross_revenue"] = financial_totals["gross_revenue"]
        run_record["discount_amount"] = financial_totals["discount_amount"]
        run_record["net_after_discount"] = financial_totals["net_after_discount"]
        run_record["vat_amount"] = financial_totals["vat_amount"]
        run_record["final_sales_total"] = financial_totals["final_sales_total"]
        run_record["reports_generated"] = report_stats
        save_logs(logs)

        print(
            f"Run {run_id} SUCCESS ({len(files)} files): "
            f"{len(calculated_rows)} loaded, {len(dup_rows)} duplicates, "
            f"{len(invalid_rows) + len(unmatched_rows)} rejected, "
            f"total={financial_totals['final_sales_total']}."
        )

    except Exception as exc:
        run_record["end_time"] = now_iso()
        run_record["status"] = "FAILED"
        run_record["error"] = str(exc)
        save_logs(logs)
        print(f"Run {run_id} FAILED: {exc}")


if __name__ == "__main__":
    main()