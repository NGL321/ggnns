"""Networks whose eigenvectors are wavelets: choose how long each scale lasts, and get the weights."""

import numpy as np

from research.wavelets.haar import basis, levels_of


def network(eigenvalues):
    """[everything, halves, quarters, ...] gives a symmetric weight matrix. Each number is an eigenvalue: 1 lasts, 0 is gone."""
    size = 2 ** (len(eigenvalues) - 1)
    scale = {
        covers: value
        for covers, value in zip([0, *(size // 2**level for level in range(len(eigenvalues) - 1))], eigenvalues)
    }
    rows = basis(size)
    return rows.T @ np.diag([scale[covers] for covers in levels_of(size)]) @ rows


def spread(vector):
    """Over how many neurons an eigenvector spreads: 1 if it sits on one, and all of them if it's even."""
    weight = np.abs(vector) ** 2
    return float(weight.sum() ** 2 / (weight**2).sum())
