import csv
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

TWO_PLACES = Decimal("0.01")


def _money(value):
    return value.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def _write_report(path, fieldnames, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(path)


def _aggregate_revenue(rows, group_field):
    totals = defaultdict(lambda: Decimal("0.00"))
    for row in rows:
        key = (row.get(group_field) or "").strip()
        net_val = Decimal(str(row.get("net") or "0"))
        totals[key] += net_val

    ranked = sorted(totals.items(), key=lambda item: item[1], reverse=True)
    return [
        {group_field: key, "revenue": f"{_money(val):.2f}"}
        for key, val in ranked
    ]


def generate_sales_reports(rows, output_dir):
    out_dir = Path(output_dir)
    counts = {}

    for group in ("store", "category", "sale_date"):
        report_rows = _aggregate_revenue(rows, group)
        out_path = out_dir / f"{group}_report.csv"
        _write_report(out_path, [group, "revenue"], report_rows)
        counts[f"{group}_rows"] = len(report_rows)

    return counts