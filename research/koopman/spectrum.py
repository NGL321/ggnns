"""Eigenvalues of the linear version while the signals stay as they are, worked out exactly."""

from fractions import Fraction


def spectrum(matrix):
    """({n: how many eigenvalues are n-th roots of 1 and no earlier ones}, how many are 0, how many are neither).

    The matrices come from whole numbers, so by Kronecker's theorem an eigenvalue that is neither has company above 1.
    """
    left = characteristic(matrix)
    zeros = 0
    while len(left) > 1 and not left[-1]:
        left, zeros = left[:-1], zeros + 1
    roots, order = {}, 0
    while len(left) > 1 and order < 120:
        order += 1
        factor = cyclotomic(order)
        while len(left) >= len(factor):
            quotient, rest = _divide(left, factor)
            if any(rest):
                break
            left = quotient
            roots[order] = roots.get(order, 0) + len(factor) - 1
    return roots, zeros, len(left) - 1


def characteristic(matrix):
    """Coefficients of det(x - matrix), the highest power first (Faddeev and LeVerrier)."""
    size = len(matrix)
    coefficients, power = [Fraction(1)], [[Fraction(0)] * size for _ in range(size)]
    for step in range(1, size + 1):
        for place in range(size):
            power[place][place] += coefficients[-1]
        columns = list(zip(*power))
        power = [[sum(a * b for a, b in zip(row, column) if a and b) for column in columns] for row in matrix]
        coefficients.append(-sum(power[place][place] for place in range(size)) / step)
    return coefficients


def cyclotomic(order, _known={}):  # noqa: B006
    """The polynomial whose roots are the n-th roots of 1 that aren't roots of an earlier order."""
    if order not in _known:
        result = [1] + [0] * (order - 1) + [-1]
        for divisor in range(1, order):
            if order % divisor == 0:
                result = _divide(result, cyclotomic(divisor))[0]
        _known[order] = result
    return _known[order]


def _divide(one, other):
    one, quotient = list(one), []
    for start in range(len(one) - len(other) + 1):
        factor = one[start]
        quotient.append(factor)
        if factor:
            for place, value in enumerate(other):
                one[start + place] -= factor * value
    return quotient, one[len(quotient) :]
