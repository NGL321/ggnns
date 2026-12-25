"""Loops in a graph."""

import numpy as np


def loop_groups(matrix):
    """Lists of neurons that hear each other, directly or through others. Neurons on no loop are left out."""
    size = len(matrix)
    reach = (matrix != 0) | np.eye(size, dtype=bool)
    for _ in range(size.bit_length()):
        reach = reach @ reach
    together = reach & reach.T
    groups = {tuple(np.flatnonzero(row)) for row in together}
    return [list(group) for group in sorted(groups) if len(group) > 1 or matrix[group[0], group[0]]]


def only_loops(matrix):
    """The same matrix without the wires that lie on no loop."""
    kept = np.zeros_like(matrix)
    for group in loop_groups(matrix):
        kept[np.ix_(group, group)] = matrix[np.ix_(group, group)]
    return kept


def dials(matrix):
    """How many products of weights around loops can be chosen freely. All other weights are a matter of units."""
    return sum(np.count_nonzero(matrix[np.ix_(group, group)]) - len(group) + 1 for group in loop_groups(matrix))


def loop_signs(matrix):
    """(is there a loop that pushes on, is there a loop that pushes back)"""
    signs = set()

    def walk(start, here, sign, seen):
        for source in np.flatnonzero(matrix[here]):
            now = sign * np.sign(matrix[here, source])
            if source == start:
                signs.add(now)
            elif source > start and source not in seen:
                walk(start, source, now, seen | {source})

    for start in range(len(matrix)):
        walk(start, start, 1, {start})
    return 1 in signs, -1 in signs
