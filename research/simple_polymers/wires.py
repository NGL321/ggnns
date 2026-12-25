"""A polymer as a matrix."""

import numpy as np
from joined import OUTPUTS, OUTSIDE

STRONG = 20.0  # a control pushes harder than any signal here


def weights(polymer):
    """Rows hear and columns send. The last three columns are A, B and the steady push.

    Also returns which neurons are switches: they stop at zero, and all others have a straight response.
    A turner is two neurons, and its first one is the one that hears.
    """
    first = np.cumsum([0, *(OUTPUTS[kind] for kind in polymer.kinds)])
    neurons = first[-1]
    matrix = np.zeros((neurons, neurons + len(OUTSIDE)))
    for source, listener, does in polymer.wires:
        column = neurons + OUTSIDE.index(source) if source in OUTSIDE else first[source[0]] + source[1]
        matrix[first[listener], column] = -STRONG if does == "control" else does
    for number, kind in enumerate(polymer.kinds):
        here = first[number]
        if kind == "keeper":
            matrix[here, here] = 1
        if kind == "turner":
            matrix[here, here + 1], matrix[here + 1, here] = -1, 1
    switches = np.zeros(neurons, bool)
    switches[[first[number] for number, kind in enumerate(polymer.kinds) if kind == "switch"]] = True
    return matrix, switches
