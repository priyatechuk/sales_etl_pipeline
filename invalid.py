def validate_rows(rows: list[dict]):
    """Split cleaned, deduplicated rows into valid_rows and rejected_rows."""
    valid_rows = []
    rejected_rows = []

    for row in rows:
        reasons = []

        tx_id = (row.get("transaction_id") or "").strip()
        qty = row.get("quantity")
        discount = row.get("discount_pct")
        sale_date = row.get("sale_date")
        payment = row.get("payment_method")

        if not tx_id:
            reasons.append("missing_transaction_id")
        if not sale_date:
            reasons.append("invalid_or_missing_sale_date")
        if qty is None or not isinstance(qty, int) or qty <= 0:
            reasons.append("invalid_quantity")
        if not payment:
            reasons.append("missing_payment_method")
        if discount is None or not (0 <= float(discount) <= 100):
            reasons.append("invalid_discount_pct")

        if reasons:
            rejected_rows.append({**row, "reject_reason": ";".join(reasons)})
        else:
            valid_rows.append(row)

    return valid_rows, rejected_rows