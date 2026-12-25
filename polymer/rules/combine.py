"""Turn one rule per axis into one list of wires."""

import numpy as np

from .wires import Wires


def combine(axes):
    """Every combination of one wire from each axis.

    Neurons are numbered with the last axis moving fastest, as in a NumPy array.
    """
    nothing = np.zeros(1, dtype=int)
    combined = Wires(nothing, nothing, nothing)
    for axis in axes:
        along = axis.wires()
        combined = Wires(
            listener=_nest(combined.listener, along.listener, axis.listeners),
            sender=_nest(combined.sender, along.sender, axis.senders),
            number=_nest(combined.number, along.number, axis.number_count()),
        )
    return combined


def _nest(outer, inner, inner_size):
    return np.add.outer(outer * inner_size, inner).ravel()
