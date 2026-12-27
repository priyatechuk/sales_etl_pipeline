def deduplicate_rows(rows: list[dict], processed_ids: set[str]):
    """Separate unique new rows from cross-run and within-run duplicate IDs."""
    seen_in_run = set()
    unique_rows = []
    duplicate_rows = []

    for row in rows:
        tx_id = (row.get("transaction_id") or "").strip()

        # Missing ID ko invalid.py mein reject_reason ke saath handle karenge
        if not tx_id:
            unique_rows.append(row)
            continue

        if tx_id in processed_ids or tx_id in seen_in_run:
            duplicate_rows.append({**row, "reject_reason": "duplicate_transaction_id"})
            continue

        seen_in_run.add(tx_id)
        unique_rows.append(row)

    return unique_rows, duplicate_rows