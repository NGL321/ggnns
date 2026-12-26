"""How large the smallest linear system is that says the same as a polymer."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from research.compiled import compiled, pointer
from research.given import weights

SEARCH = Path(__file__).parent / "fast" / "search.c"
NEURONS = 9  # as in fast/polymer.h
READOUT = -1
NOT_SHUT = 100
LARGEST = 72  # as in fast/search.c


@dataclass
class Found:
    """size        for each polymer; below 0 if the search stopped at that size without an end; 0 if it says nothing
    by_length   how large the table of pasts and futures has to be if both have at most 0, 1, 2 or 3 steps
    unfolded    the longest past or future that was needed
    """

    size: np.ndarray
    by_length: np.ndarray
    unfolded: np.ndarray


def smallest_linear(polymers, length=60, watched=None, as_weight=False, tests=150, extra=150, seed=0, most=None):
    """Search for one system for each polymer that is right about all test words of this length.

    watched    what the system has to say: the readout, or for one gate a yes or no after every step.
               A neuron's number asks if this switch lets something through, and NOT_SHUT + k if gate k isn't held shut
    as_weight  True if a control is a wire with a weight of -20, as in the first two experiments, instead of on or off
    most       stop at this size, one number for each polymer
    """
    count = len(polymers)
    neurons, matrices, gates = _pack(polymers)
    watched = np.full(count, READOUT) if watched is None else np.asarray(watched)
    most = np.full(count, LARGEST) if most is None else np.minimum(most, LARGEST)
    sizes, unfolded = np.zeros(count, np.int32), np.zeros(count, np.int32)
    by_length = np.zeros((count, 4), np.int32)
    compiled(SEARCH).find_all(
        count, *map(pointer, (neurons, matrices, gates, watched.astype(np.int32))), int(as_weight), pointer(most.astype(np.int32)),
        extra, tests, length, seed,
        *map(pointer, (sizes, by_length, unfolded)),
    )  # fmt: skip
    return Found(sizes, by_length, unfolded)


def _pack(polymers):
    neurons = np.zeros(len(polymers), np.int32)
    matrices = np.zeros((len(polymers), NEURONS, NEURONS + 3), np.int64)
    gates = np.zeros((len(polymers), NEURONS), np.int32)
    for number, polymer in enumerate(polymers):
        matrix, switches = weights(polymer)
        size = neurons[number] = len(switches)
        matrices[number, :size, : size + 3] = matrix
        gates[number, :size] = np.cumsum(switches) * switches
    return neurons, matrices, gates
