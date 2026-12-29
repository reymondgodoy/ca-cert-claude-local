"""Order pricing: line totals, discounts and tax, in integer cents."""


def line_total(unit_cents: int, quantity: int) -> int:
    """The price of one order line."""
    if quantity < 0:
        raise ValueError("quantity must not be negative")
    return unit_cents * quantity


def bulk_price(unit_cents: int, quantity: int) -> int:
    """The line total, 10% off for 10 or more items, rounded half up to the cent."""
    total = line_total(unit_cents, quantity)
    if quantity < 10:
        return total
    return (total * 90 + 50) // 100


def tiered_price(unit_cents: int, quantity: int) -> int:
    """The line total, 15% off for 50 or more items and 10% off for 10 to 49,
    rounded half up to the cent."""
    total = line_total(unit_cents, quantity)
    if quantity >= 50:
        return (total * 85 + 50) // 100
    return bulk_price(unit_cents, quantity)


def subtotal(lines: list[tuple[int, int]]) -> int:
    """The sum of every (unit_cents, quantity) line, each at its tiered price."""
    return sum(tiered_price(unit, quantity) for unit, quantity in lines)


def with_tax(cents: int, rate_percent: int) -> int:
    """`cents` plus tax at `rate_percent`, rounded half up to the cent."""
    return cents + (cents * rate_percent + 50) // 100


def shipping_cents(subtotal_cents: int) -> int:
    """Free shipping from 5000 cents up; a flat 499 cents below that."""
    if subtotal_cents >= 5000:
        return 0
    return 499


def staff_price(subtotal_cents: int) -> int:
    """The subtotal less 12.5% staff discount, rounded half up to the cent."""
    # 87.5% is 7/8; adding 4 before dividing by 8 rounds half up.
    return (subtotal_cents * 7 + 4) // 8


TUESDAY = 1  # as returned by datetime.date.weekday(), where Monday is 0


def senior_tuesday_price(subtotal_cents: int, age: int, weekday: int) -> int:
    """The subtotal less 10% for customers aged 65 or over on Tuesdays,
    rounded half up to the cent.

    `subtotal_cents` is the order already at its tiered price (see `subtotal`),
    so the senior discount is taken after the tiered discount.
    """
    if age < 65 or weekday != TUESDAY:
        return subtotal_cents
    return (subtotal_cents * 90 + 50) // 100


def loyalty_points(lines: list[tuple[int, int]], tax_rate_percent: int) -> int:
    """One point per full 100 cents paid for the goods, tax included, shipping not."""
    return with_tax(subtotal(lines), tax_rate_percent) // 100

