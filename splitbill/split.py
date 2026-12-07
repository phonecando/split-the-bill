"""Who pays what. Every amount out of here is in cents."""

from .money import percent_of, to_cents


def with_extras(subtotal, tax_percent=0, tip_percent=0):
    """A subtotal in cents with its tax and tip on top (both on the subtotal)."""
    return subtotal + percent_of(subtotal, tax_percent) + percent_of(subtotal, tip_percent)


def even(total, people, tax_percent=0, tip_percent=0):
    """Split a bill evenly: each person's share."""
    _check_people(people)
    bill = with_extras(to_cents(total), tax_percent, tip_percent)
    return _spread(bill, [1] * people)


def bill_total(items, tax_percent=0, tip_percent=0):
    """What the restaurant gets for these items."""
    return with_extras(sum(to_cents(price) for price, _ in items), tax_percent, tip_percent)


def by_items(items, people, tax_percent=0, tip_percent=0):
    """Split by what each person had: each person's share.

    items: (price, eaters) pairs; eaters are the indexes of the people who
    shared it, and an empty list means everyone. Each person pays tax and
    tip on what they had.
    """
    _check_people(people)
    subtotals = [0] * people
    for price, eaters in items:
        eaters = list(eaters) or list(range(people))
        for who in eaters:
            if not 0 <= who < people:
                raise ValueError(f"nobody is person {who}")
        for who, cents in zip(eaters, _spread(to_cents(price), [1] * len(eaters))):
            subtotals[who] += cents
    subtotal = sum(subtotals)
    tax = _spread(percent_of(subtotal, tax_percent), subtotals)
    tip = _spread(percent_of(subtotal, tip_percent), subtotals)
    return [s + t + p for s, t, p in zip(subtotals, tax, tip)]


def _spread(amount, weights):
    """Split amount cents in proportion to weights, losing no cent.

    Each share gets its rounded-down part and the leftover cents go to the
    largest remainders, so the shares always add up to amount.
    """
    if amount == 0:
        return [0] * len(weights)
    total = sum(weights)
    if total == 0:  # nothing to weigh by: share alike
        weights, total = [1] * len(weights), len(weights)
    shares = [amount * weight // total for weight in weights]
    leftovers = sorted(
        range(len(weights)),
        key=lambda who: (-(amount * weights[who] % total), who),
    )
    for who in leftovers[: amount - sum(shares)]:
        shares[who] += 1
    return shares


def _check_people(people):
    if people < 1:
        raise ValueError("someone has to pay")
