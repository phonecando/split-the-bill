"""Who pays what. Every amount out of here is in cents."""

from .money import percent_of, to_cents


def with_extras(subtotal, tax_percent=0, tip_percent=0):
    """A subtotal in cents with its tax and tip on top (both on the subtotal)."""
    return subtotal + percent_of(subtotal, tax_percent) + percent_of(subtotal, tip_percent)


def even(total, people, tax_percent=0, tip_percent=0):
    """Split a bill evenly: each person's share."""
    _check_people(people)
    bill = with_extras(to_cents(total), tax_percent, tip_percent)
    share = round(bill / people)
    return [share] * people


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
        each = round(to_cents(price) / len(eaters))
        for who in eaters:
            subtotals[who] += each
    return [with_extras(s, tax_percent, tip_percent) for s in subtotals]


def _check_people(people):
    if people < 1:
        raise ValueError("someone has to pay")
