from decimal import Decimal, ROUND_HALF_UP


CENT = Decimal("0.01")


def calculate_fee(amount: Decimal | str | int | float) -> Decimal:
    """Return a 3% fee with a USD 2.00 minimum, rounded to cents."""
    value = Decimal(str(amount))
    return max((value * Decimal("0.03")).quantize(CENT, rounding=ROUND_HALF_UP), Decimal("2.00"))
