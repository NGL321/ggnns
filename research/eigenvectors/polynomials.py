"""Exact arithmetic with polynomials: lists of fractions, highest power first."""


def slope(one):
    return [value * (len(one) - 1 - place) for place, value in enumerate(one[:-1])]


def minus(one, other):
    size = max(len(one), len(other))
    one, other = [0] * (size - len(one)) + one, [0] * (size - len(other)) + other
    return trim([a - b for a, b in zip(one, other)])


def trim(one):
    """Without the zeros in front."""
    start = next((place for place, value in enumerate(one) if value), len(one))
    return one[start:]


def divide(one, other):
    """(how often `other` fits, what is left)"""
    left, fits = list(one), []
    while len(left) >= len(other):
        fits.append(left[0] / other[0])
        left = [a - fits[-1] * b for a, b in zip(left, other + [0] * len(left))][1:]
    return fits, trim(left)


def common(one, other):
    """The largest polynomial that divides both, starting with 1."""
    while other:
        one, other = other, divide(one, other)[1]
    return [value / one[0] for value in one]
