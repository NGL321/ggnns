"""One eigenvector."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Eigenvector:
    """A pattern that keeps its shape while the polymer runs.

    value    its eigenvalue: L v = value * v
    vector   v, with one number for every signal and neuron
    before   where an eigenvalue has fewer eigenvectors than it should, the vectors that fill the gap. Each
             turns into the one before it as the polymer runs, and the first of them into v
    """

    value: complex
    vector: np.ndarray
    before: tuple = ()

    @property
    def step(self):
        """What one step x <- x - Lx multiplies the pattern by."""
        return 1 - self.value
