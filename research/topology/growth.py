"""Whether what goes round in a group of linked loops dies away, stays or grows."""

from itertools import permutations

import numpy as np


def growth(group, wires):
    """The largest factor per step. 0: gone after a few steps. 1: it stays, or grows steadily. Above 1: it runs away."""
    counts = _around(group, wires)
    lowest, highest = min(counts), max(counts)
    roots = np.roots([counts.get(delay, 0) for delay in range(lowest, highest + 1)])
    return max(abs(roots), default=0.0)


def _around(group, wires):
    """{delay: how much comes back}: 1 minus every loop, plus every pair of loops that don't touch, and so on."""
    size, place = len(group), {point: number for number, point in enumerate(group)}
    entries = [[{0: 1} if row == column else {} for column in range(size)] for row in range(size)]
    for source, listener, _, delays in wires:
        entry = entries[place[listener]][place[source]]
        for delay, weight in delays:
            entry[delay] = entry.get(delay, 0) - weight
    total = {}
    for order in permutations(range(size)):
        term = {0: (-1) ** sum(order[late] < order[early] for late in range(size) for early in range(late))}
        for row, column in enumerate(order):
            term = _multiply(term, entries[row][column])
        for delay, weight in term.items():
            total[delay] = total.get(delay, 0) + weight
    return {delay: weight for delay, weight in total.items() if weight}


def _multiply(one, other):
    result = {}
    for delay, weight in one.items():
        for more, factor in other.items():
            result[delay + more] = result.get(delay + more, 0) + weight * factor
    return result
