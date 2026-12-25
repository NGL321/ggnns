"""The measures of this exploration, for many polymers at once. Signals are tosses of a fair coin."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from research.compiled import compiled, pointer
from research.given import weights

FAST = Path(__file__).parent / "fast" / "information.c"
NEURONS = 6  # as in fast/polymer.h
EXACT = 8  # steps for which every history is played


@dataclass
class Readouts:
    """same         two polymers with the same number have the same readouts for every history, maybe with A and B swapped
    entropy      bits of the readout
    alone        what A's whole history explains of it, and what B's does
    read         [signal, steps back]: what this one signal explains
    difference   [signal, steps back]: how often the readout changes if only this signal is flipped
    """

    same: np.ndarray
    entropy: np.ndarray
    alone: np.ndarray
    read: np.ndarray
    difference: np.ndarray


def readouts(polymers, steps=EXACT):
    """Exact, over all 4 ** steps histories."""
    count = len(polymers)
    same, bits = np.zeros((count, 2), np.uint64), np.zeros((count, 3))
    read, difference = np.zeros((count, 2, steps)), np.zeros((count, 2, steps))
    compiled(FAST).describe_all(*_packed(polymers), steps, *map(pointer, (same, bits, read, difference)))
    return Readouts(same.min(axis=1), bits[:, 0], bits[:, 1:], read, difference)


def situations(polymers, steps=20, ahead=5, most=1500):
    """How many situations have to be told apart after each number of steps, and their entropy in bits.

    Two histories are one situation if no future of up to `ahead` steps makes the readouts differ.
    -1 from the step on at which there are more than `most`.
    """
    shape = len(polymers), steps + 1
    number, bits = np.zeros(shape, np.int32), np.zeros(shape)
    compiled(FAST).count_situations_of_all(*_packed(polymers), steps, ahead, most, *map(pointer, (number, bits)))
    return number, bits


def flip_long_ago(polymers, steps=20, histories=1000):
    """[polymer, signal, steps back]: how often a flip still changes the readout. A sample, right to about 3 points."""
    difference = np.zeros((len(polymers), 2, steps))
    compiled(FAST).flip_long_ago_in_all(*_packed(polymers), steps, histories, pointer(difference))
    return difference


def strengths(polymers, steps=6):
    """For every switch: the bits its two wires carry, and the bits lost when one of them carries something else.

    [polymer, neuron, signal or control]. 0 for neurons that aren't switches: what goes into those is never lost.
    """
    shape = len(polymers), NEURONS, 2
    carried, through = np.zeros(shape), np.zeros(shape)
    compiled(FAST).strengths_of_all(*_packed(polymers), steps, *map(pointer, (carried, through)))
    return carried, through


def _packed(polymers):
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
    return len(polymers), *map(pointer, (neurons, matrices, switches, hears))
