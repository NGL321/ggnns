"""How much of what's inside can be moved from outside, and how much of it shows? Kalman's two tests, for polymers without a
switch.
"""

import numpy as np

from research.weights.weighted import NEURONS

A, B = NEURONS, NEURONS + 1


def steered(bench, signals=(A, B)):
    """For each polymer: how many numbers inside can be moved independently of each other."""
    return _ranks(bench, lambda matrix, size, place: (matrix, bench.weights[place][:size][:, list(signals)]))


def seen(bench):
    """For each polymer: how many numbers inside can be worked out from the readout, if one watches for a while."""
    return _ranks(bench, lambda matrix, size, place: (matrix.T, np.eye(size)[:, :1]))


def _ranks(bench, parts):
    result = []
    for place in range(len(bench)):
        size = bench.neurons[place]
        matrix, columns = parts(bench.weights[place][:size, :size], size, place)
        spread = [columns]
        for _ in range(size - 1):
            spread.append(matrix @ spread[-1])
        table = np.hstack(spread)
        longest = np.linalg.norm(table, axis=0)
        table = table[:, longest > 0] / longest[longest > 0]
        result.append(int(np.linalg.matrix_rank(table, tol=1e-9)) if table.size else 0)
    return np.array(result)
