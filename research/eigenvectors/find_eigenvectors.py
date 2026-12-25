"""All eigenvectors of a Laplacian."""

import numpy as np
from chains import chains
from characteristic import characteristic
from eigenvector import Eigenvector
from null_space import TINY
from roots import roots


def find_eigenvectors(laplacian, signals=0):
    """[Eigenvector]. Together with the vectors that fill gaps, they are a basis.

    With `signals`, the eigenvectors for 0 show what each held signal leaves behind once all else has settled.
    """
    groups = [(value, often, _solve(laplacian, value, often)) for value, often in roots(characteristic(laplacian))]
    whole = np.array([vector for *_, found in groups for chain in found for vector in chain]).T
    listens = np.linalg.inv(whole)
    result, start = [], 0
    for value, often, found in groups:
        columns, start = slice(start, start + often), start + often
        if value == 0 and signals:
            stays = whole[:, columns] @ listens[columns, :signals]
            found = _solve(laplacian, value, often, _tidy(stays).T)
        result += [Eigenvector(_real(value), _real(chain[0]), tuple(map(_real, chain[1:]))) for chain in found]
    return result


def _solve(laplacian, value, often, first=()):
    """One step does x - Lx, and the eigenvalue does (1 - value) x. What's left is their difference."""
    return chains(value * np.eye(len(laplacian)) - laplacian, often, first)


def _tidy(matrix):
    return np.where(np.abs(matrix) < TINY, 0, matrix)


def _real(one):
    """Without an imaginary part, if there is none."""
    return one.real if np.abs(np.imag(one)).max() < TINY else one
