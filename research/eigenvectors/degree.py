"""Three ways to count the degree of a neuron."""

import numpy as np

DEGREES = ("once", "in", "out")


def degree(matrix, signals, count):
    """How much of its own value each neuron lets go of in one step.

    once   1 for every neuron, which is what the rule x <- Wx does. A signal is held, so it lets go of nothing
    in     as much as the neuron hears: its row, added up without signs
    out    as much as the neuron sends: its column, added up without signs
    """
    if count == "once":
        return np.array([0.0] * signals + [1.0] * (len(matrix) - signals))
    return np.abs(matrix).sum(axis={"in": -1, "out": -2}[count])
