"""Polymers as plain arrays, for the C code of the explorations."""

import numpy as np

from research.compiled import pointer
from research.given import weights

NEURONS = 6  # as in fast/polymer.h


def packed(polymers, as_weight=False):
    """The first arguments of every C function that takes polymers.

    as_weight  True if a control is a wire with a weight of -20, as in the first two experiments, instead of on or off
    """
    neurons = np.zeros(len(polymers), np.int32)
    matrices = np.zeros((len(polymers), NEURONS, NEURONS + 3), np.int64)
    switches = np.zeros((len(polymers), NEURONS), np.int32)
    hears = np.zeros(len(polymers), np.int32)
    for number, polymer in enumerate(polymers):
        matrix, is_switch = weights(polymer)
        size = neurons[number] = len(is_switch)
        matrices[number, :size, : size + 3] = matrix
        switches[number, :size] = is_switch
        sources = {source for sources in polymer.sources for source in sources}
        hears[number] = ("A" in sources) + 2 * ("B" in sources)
    return len(polymers), *map(pointer, (neurons, matrices, switches, hears)), int(as_weight)
