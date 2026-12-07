"""Money in whole cents, so nothing gets lost to floating point."""

from decimal import ROUND_HALF_UP, Decimal


def to_cents(amount):
    """12.5, "12.50" or Decimal("12.5") -> 1250."""
    return _whole(Decimal(str(amount)) * 100)


def percent_of(cents, percent):
    """percent% of cents, to the nearest cent."""
    return _whole(Decimal(cents) * Decimal(str(percent)) / 100)


def dollars(cents):
    """3334 -> "$33.34"."""
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}${cents // 100}.{cents % 100:02d}"


def _whole(value):
    return int(value.quantize(Decimal(1), rounding=ROUND_HALF_UP))
