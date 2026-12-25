"""The Laplacian of a polymer."""

import numpy as np
from degree import degree


def laplacian(matrix, signals, count):
    """The degrees on the diagonal, minus the wires. One step is x <- x - Lx."""
    return np.diag(degree(matrix, signals, count)) - matrix
