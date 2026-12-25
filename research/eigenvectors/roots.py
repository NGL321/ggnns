"""The roots of a polynomial, and how often each one occurs."""

from fractions import Fraction

import numpy as np
from polynomials import common, divide, minus, slope


def roots(polynomial):
    """[(root, how often)] for whole-number coefficients, highest power first.

    Rounding pulls repeated roots apart. So they are sorted out first, by exact arithmetic (Yun's method).
    """
    whole = [Fraction(value) for value in polynomial]
    shared = common(whole, slope(whole))
    single, rest = divide(whole, shared)[0], divide(slope(whole), shared)[0]
    found, often = [], 1
    while len(single) > 1:
        rest = minus(rest, slope(single))
        factor = common(single, rest)
        found += [(_clean(root), often) for root in np.roots([float(value) for value in factor])]
        single, rest = divide(single, factor)[0], divide(rest, factor)[0]
        often += 1
    return sorted(found, key=lambda one: (round(one[0].real, 9), round(one[0].imag, 9)))


def _clean(root):
    return complex(round(root.real, 13) + 0.0, round(root.imag, 13) + 0.0)
