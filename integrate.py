import csv
from pathlib import Path


def load_master_csv(csv_path, key_col):
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Master CSV not found: {path}")

    lookup = {}
    duplicates = []

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            key = (row.get(key_col) or "").strip().upper()
            if not key:
                continue
            if key in lookup:
                duplicates.append(key)
            lookup[key] = {
                (k or "").strip(): (v.strip() if isinstance(v, str) else v)
                for k, v in row.items()
            }

    return lookup, duplicates


def integrate_sales(
    valid_rows,
    customers_path,
    products_path,
    run_id,
    customer_key_col="customer_id",
    product_key_col="product_id",
):
    cust_map, cust_dups = load_master_csv(customers_path, customer_key_col)
    prod_map, prod_dups = load_master_csv(products_path, product_key_col)

    matched_rows = []
    rejected_rows = []
    unmatched_customers = 0
    unmatched_products = 0

    for row in valid_rows:
        cid = (row.get("customer_id") or "").strip().upper()
        pid = (row.get("product_id") or "").strip().upper()

        cust = cust_map.get(cid)
        prod = prod_map.get(pid)

        reasons = []
        if cust is None:
            unmatched_customers += 1
            reasons.append(f"Unknown customer_id: {cid or '<blank>'}")
        if prod is None:
            unmatched_products += 1
            reasons.append(f"Unknown product_id: {pid or '<blank>'}")

        if reasons:
            rejected_rows.append({
                **row,
                "run_id": run_id,
                "reject_reason": "; ".join(reasons),
            })
            continue

        matched_rows.append({
            **row,
            "run_id": run_id,
            "customer": cust.get("name") or "",
            "customer_city": cust.get("city") or "",
            "product": prod.get("product_name") or "",
            "category": prod.get("category") or "",
            "unit_price": prod.get("price") or "",
        })

    stats = {
        "integrated_count": len(matched_rows),
        "rejected_count": len(rejected_rows),
        "unmatched_customers": unmatched_customers,
        "unmatched_products": unmatched_products,
        "customer_master_dups": len(cust_dups),
        "product_master_dups": len(prod_dups),
    }
    return matched_rows, rejected_rows, stats