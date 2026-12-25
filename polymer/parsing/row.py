"""Neurons that are wired alike."""

from dataclasses import dataclass

import numpy as np

from ..building import Neurons


@dataclass(eq=False)
class Row:
    """One vertex found by parsing.

    members   positions of its neurons in the flat graph, in order
    neurons   what kind of neurons they are
    parent    the block it is in
    """

    members: np.ndarray
    neurons: Neurons
    parent: object = None

    def rows(self):
        return [self]
