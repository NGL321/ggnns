"""The signals and neurons of a polymer as one graph."""

import numpy as np
from polymers import OUTPUTS, OUTSIDE, weights


def graph(polymer):
    """(names, matrix, number of signals). Rows hear and columns send.

    The signals that the polymer uses come first, then its neurons: "0" is read out, and "1y" is the
    second neuron of a turner. Only the signs of the weights are kept.
    """
    wired, _ = weights(polymer)
    neurons = len(wired)
    signals = [name for name in OUTSIDE if any(name in heard for heard in polymer.sources)]
    columns = [neurons + OUTSIDE.index(name) for name in signals] + list(range(neurons))
    matrix = np.zeros((len(columns), len(columns)))
    matrix[len(signals) :] = np.sign(wired[:, columns])
    ports = [f"{number}{port}" for number, kind in enumerate(polymer.kinds) for port in ("", "y")[: OUTPUTS[kind]]]
    return signals + ports, matrix, len(signals)
