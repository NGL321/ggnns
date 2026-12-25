"""Laplacians that can only have real eigenvalues, because they give something up."""

import numpy as np


def without_direction(matrix):
    """Every wire goes both ways, at half its weight."""
    both = (matrix + matrix.T) / 2
    return np.diag((np.abs(matrix) + np.abs(matrix.T)).sum(axis=1) / 2) - both


def magnetic(matrix, turn=0.25):
    """The magnetic signed Laplacian of He et al. (2022), equation 1. A direction becomes an angle."""
    both = (matrix + matrix.T) / 2
    angles = 2 * np.pi * turn * (matrix - matrix.T)
    return np.diag((np.abs(matrix) + np.abs(matrix.T)).sum(axis=1) / 2) - both * np.exp(1j * angles)


def rounded(matrix):
    """Its eigenvalues, as a label."""
    return tuple(np.round(np.linalg.eigvalsh(matrix), 5) + 0.0)
