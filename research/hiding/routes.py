"""Of all wires, keep those on a route from a signal to the readout."""

import numpy as np


def on_a_route(wires, readout=0):
    """The same matrix, without what nothing reaches or nobody listens to. The signals are in the last columns."""
    neurons = len(wires)
    hears = wires[:, :neurons] != 0
    reached, heard = (wires[:, neurons:] != 0).any(axis=1), np.zeros(neurons, bool)
    heard[readout] = True
    useful = _spread(reached, hears) & _spread(heard, hears.T)
    kept = np.where(useful[:, None], wires, 0)
    kept[:, :neurons] = np.where(useful, kept[:, :neurons], 0)
    return kept


def _spread(some, hears):
    """Everyone who hears one of them, everyone who hears those, and so on."""
    while True:
        more = some | hears[:, some].any(axis=1)
        if (more == some).all():
            return some
        some = more
