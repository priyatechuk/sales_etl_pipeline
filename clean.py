from datetime import datetime

def clean_payment(val):
    s = (val or "").strip().lower()
    mapping = {
        "card": "Card",
        "debit card": "Card",
        "cash": "Cash",
    }
    return mapping.get(s, s.title() if s else None)

def parse_int(val):
    try:
        return int((val or "").strip())
    except ValueError:
        return None

def parse_date(val):
    s = (val or "").strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def clean_row(row: dict) -> dict:
    return {
        **row,
        "transaction_id": (row.get("transaction_id") or "").strip(),
        "customer_id": (row.get("customer_id") or "").strip().upper(),
        "product_id": (row.get("product_id") or "").strip().upper(),
        "quantity": parse_int(row.get("quantity")),
        "discount_pct": float((row.get("discount_pct") or "0").strip() or 0),
        "payment_method": clean_payment(row.get("payment_method")),
        "sale_date": parse_date(row.get("sale_date")),
        "store": (row.get("store") or "").strip().title(),
    }