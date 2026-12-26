"""What a wire can do to a signal if there's no switch on the way: delays, sums and loops, as one fraction.

z means one step later. A relay is z, a keeper is z / (1 - z), which stands for z + z² + z³ + ..., and a turner's first
output is z / (1 + z²). Polynomials are tuples of whole numbers, the lowest power first. A fraction is a pair of them in
lowest terms, and its denominator starts with 1.
"""

from fractions import Fraction
from functools import cache

ZERO, ONE = ((), (1,)), ((1,), (1,))
DELAY = ((0, 1), (1,))
SINCE_THE_START = ((1,), (1, -1))  # 1 + z + z² + ...: what a single pulse at the start has to go through to stay on


def _trim(polynomial):
    end = len(polynomial)
    while end and not polynomial[end - 1]:
        end -= 1
    return tuple(polynomial[:end])


def _plus(one, other):
    size = max(len(one), len(other))
    return _trim([(one[k] if k < len(one) else 0) + (other[k] if k < len(other) else 0) for k in range(size)])


def _times(one, other):
    if not one or not other:
        return ()
    result = [0] * (len(one) + len(other) - 1)
    for i, left in enumerate(one):
        if left:
            for j, right in enumerate(other):
                result[i + j] += left * right
    return _trim(result)


def _divide(one, other):
    """Quotient and rest, from the highest power down."""
    rest, quotient = [Fraction(value) for value in one], [Fraction(0)] * max(0, len(one) - len(other) + 1)
    for place in range(len(quotient) - 1, -1, -1):
        factor = rest[place + len(other) - 1] / other[-1]
        quotient[place] = factor
        if factor:
            for k, value in enumerate(other):
                rest[place + k] -= factor * value
    return _trim(quotient), _trim(rest)


def _shared(one, other):
    while other:
        one, other = other, _divide(one, other)[1]
    return one


@cache
def fraction(above, below):
    """The two polynomials in lowest terms."""
    if not above:
        return ZERO
    shared = _shared(above, below)
    above, below = _divide(above, shared)[0], _divide(below, shared)[0]
    first = below[0]
    above, below = [value / first for value in above], [value / first for value in below]
    assert all(value.denominator == 1 for value in (*above, *below))
    return tuple(map(int, above)), tuple(map(int, below))


@cache
def add(one, other):
    if one == ZERO:
        return other
    if other == ZERO:
        return one
    return fraction(_plus(_times(one[0], other[1]), _times(other[0], one[1])), _times(one[1], other[1]))


@cache
def multiply(one, other):
    return ZERO if ZERO in (one, other) else fraction(_times(one[0], other[0]), _times(one[1], other[1]))


@cache
def loop(gain):
    """1 / (1 - gain): what comes out if a signal goes around again and again."""
    return fraction(gain[1], _plus(gain[1], tuple(-value for value in gain[0])))


def scale(one, factor):
    return tuple(value * factor for value in one[0]) if factor else (), one[1] if factor else (1,)


def later(one, steps):
    return ((0,) * steps + one[0], one[1]) if one[0] else ZERO


def earlier(one, steps):
    assert not any(one[0][:steps])
    return (one[0][steps:], one[1]) if one[0] else ZERO


def first_step(one):
    """After how many steps the first thing comes out."""
    return next(place for place, value in enumerate(one[0]) if value)


@cache
def series(one, length):
    """What comes out for a single pulse of 1: at once, one step later, and so on."""
    above, below = one
    result = []
    for step in range(length):
        value = above[step] if step < len(above) else 0
        result.append(value - sum(below[k] * result[step - k] for k in range(1, min(step, len(below) - 1) + 1)))
    return tuple(result)
