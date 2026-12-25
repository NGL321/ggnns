"""What a matrix takes to zero."""

import numpy as np

TINY = 1e-8


def null_space(matrix):
    """Its basis as columns, made easy to read: each has a 1 where all others have a 0."""
    _, sizes, rows = np.linalg.svd(matrix)
    basis = rows[np.sum(sizes > TINY * max(1.0, sizes.max())) :].conj().T
    pivots = 0
    for row in range(len(basis)):
        if pivots == basis.shape[1]:
            break
        best = pivots + np.argmax(np.abs(basis[row, pivots:]))
        if abs(basis[row, best]) < TINY:
            continue
        basis[:, [pivots, best]] = basis[:, [best, pivots]]
        basis[:, pivots] /= basis[row, pivots]
        others = np.arange(basis.shape[1]) != pivots
        basis[:, others] -= np.outer(basis[:, pivots], basis[row, others])
        pivots += 1
    basis[np.abs(basis) < TINY] = 0
    return basis
