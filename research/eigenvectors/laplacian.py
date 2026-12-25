"""The Laplacian of a polymer."""

import numpy as np
from degree import degree


def laplacian(matrix, signals, count):
    """The degrees on the diagonal, minus the wires. One step is x <- x - Lx. Also for a stack of matrices."""
    return degree(matrix, signals, count)[..., None] * np.eye(matrix.shape[-1]) - matrix
