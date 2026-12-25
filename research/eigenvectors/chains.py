"""Eigenvectors of one eigenvalue, and what stands in for missing ones."""

import numpy as np
from null_space import TINY, null_space


def chains(shifted, often, first=()):
    """A basis of everything that `shifted` takes to zero sooner or later, as lists of vectors.

    `shifted` is one step of the polymer minus what the eigenvalue does. The first vector of a list is an
    eigenvector. Each later one turns into the one before it: shifted @ v[k] = v[k - 1].
    `first` holds vectors to use where they fit.
    """
    spaces = [np.zeros((len(shifted), 0))]
    while spaces[-1].shape[1] < often:
        spaces.append(null_space(np.linalg.matrix_power(shifted, len(spaces))))
    found = []
    for length in range(len(spaces) - 1, 0, -1):
        taken = [*spaces[length - 1].T, *(chain[length - 1] for chain in found)]
        for vector in [*first, *spaces[length].T[::-1]]:
            chain = _walk_down(shifted, vector, length)
            if chain and _adds(vector, taken):
                found.append(chain)
                taken.append(vector)
    return found


def _walk_down(shifted, vector, length):
    """The list that ends with this vector, or nothing if it isn't gone after `length` steps."""
    chain = [vector]
    for _ in range(length - 1):
        chain.insert(0, shifted @ chain[0])
    return chain if np.abs(shifted @ chain[0]).max() < TINY else None


def _adds(vector, taken):
    if not taken:
        return np.abs(vector).max() > TINY
    basis = np.array(taken).T
    left = vector - basis @ np.linalg.lstsq(basis, vector, rcond=None)[0]
    return np.abs(left).max() > TINY
