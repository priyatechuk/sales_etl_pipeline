from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

DEFAULT_VAT_RATE = Decimal("0.20")
TWO_PLACES = Decimal("0.01")


def money(value):
    return value.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def _to_decimal(value, default=None):
    if value is None or str(value).strip() == "":
        return default
    try:
        dec = Decimal(str(value).strip())
    except InvalidOperation:
        return default
    return dec if dec.is_finite() else default


def calculate_financials(rows, vat_rate=DEFAULT_VAT_RATE):
    rate = _to_decimal(vat_rate, default=DEFAULT_VAT_RATE)
    calculated_rows = []

    totals = {
        "gross_revenue": Decimal("0.00"),
        "discount_amount": Decimal("0.00"),
        "net_after_discount": Decimal("0.00"),
        "vat_amount": Decimal("0.00"),
        "final_sales_total": Decimal("0.00"),
    }

    for row in rows:
        qty = _to_decimal(row.get("quantity"))
        unit_price = _to_decimal(row.get("unit_price"))
        discount_pct = _to_decimal(row.get("discount_pct"), default=Decimal("0"))

        if qty is None or unit_price is None:
            raise ValueError(
                f"Missing quantity or unit_price for {row.get('transaction_id')}"
            )

        gross = money(unit_price * qty)
        discount_amount = money(gross * (discount_pct / Decimal("100")))
        net = money(gross - discount_amount)
        vat = money(net * rate)
        total = money(net + vat)

        totals["gross_revenue"] += gross
        totals["discount_amount"] += discount_amount
        totals["net_after_discount"] += net
        totals["vat_amount"] += vat
        totals["final_sales_total"] += total

        calculated_rows.append({
            **row,
            "payment": (
                row.get("payment_method") or row.get("payment") or ""
            ).strip().lower(),
            "gross": f"{gross:.2f}",
            "discount_amount": f"{discount_amount:.2f}",
            "net": f"{net:.2f}",
            "vat": f"{vat:.2f}",
            "total": f"{total:.2f}",
        })

    summary_totals = {k: f"{money(v):.2f}" for k, v in totals.items()}
    return calculated_rows, summary_totals