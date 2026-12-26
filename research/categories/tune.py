"""Straight wires that play a given tune: a fraction whose series starts with these numbers."""

from fractions import Fraction

from research.categories.rational import ZERO, fraction, series

LONGEST = 12  # terms of the rule by which each number follows from earlier ones


def tune(values):
    """None if there's no short rule behind them."""
    values = [Fraction(float(value)).limit_denominator(1000) for value in values]
    if not any(values):
        return ZERO
    below = _rule(values)
    if len(below) > LONGEST + 1 or 2 * len(below) > len(values):
        return None
    above = [
        sum(below[k] * values[step - k] for k in range(min(step, len(below) - 1) + 1)) for step in range(len(values))
    ]
    while above and not above[-1]:
        above.pop()
    if len(above) > 2 * LONGEST or any(value.denominator != 1 for value in (*above, *below)):
        return None
    found = fraction(tuple(map(int, above)), tuple(map(int, below)))
    return found if list(series(found, len(values))) == values else None


def _rule(values):
    """The shortest list of factors c with c[0] = 1 and c[0] v[t] + c[1] v[t-1] + ... = 0 from some step on (Berlekamp and
    Massey)."""
    best, before = [Fraction(1)], [Fraction(1)]
    size, since, last = 0, 1, Fraction(1)
    for step, value in enumerate(values):
        off = value + sum(best[k] * values[step - k] for k in range(1, min(len(best), step + 1)))
        if not off:
            since += 1
            continue
        kept, factor = list(best), off / last
        best += [Fraction(0)] * (len(before) + since - len(best))
        for k, one in enumerate(before):
            best[k + since] -= factor * one
        if 2 * size <= step:
            size, before, last, since = step + 1 - size, kept, off, 1
        else:
            since += 1
    while len(best) > 1 and not best[-1]:
        best.pop()
    return best
