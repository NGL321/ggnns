"""The measures of this exploration, for many polymers at once. Signals are tosses of a fair coin.

A switch is on or off. With as_weight, a control pushes with -20 instead, as in the first two experiments.
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from research.compiled import compiled, pointer
from research.packed import NEURONS, packed

FAST = Path(__file__).parent / "fast" / "information.c"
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


def readouts(polymers, steps=EXACT, as_weight=False):
    """Exact, over all 4 ** steps histories."""
    count = len(polymers)
    same, bits = np.zeros((count, 2), np.uint64), np.zeros((count, 3))
    read, difference = np.zeros((count, 2, steps)), np.zeros((count, 2, steps))
    compiled(FAST).describe_all(*packed(polymers, as_weight), steps, *map(pointer, (same, bits, read, difference)))
    return Readouts(same.min(axis=1), bits[:, 0], bits[:, 1:], read, difference)


@dataclass
class Situations:
    """Two histories are one situation if no future tells them apart.

    number   [polymer, step]: how many situations there can be after so many steps
    bits     [polymer, step]: how many bits it takes to say which one it is
             Both are -1 once too many have come up
    effect   how many steps one signal can matter at most, -1 if there's no limit, and -2 if that wasn't tried because
             the number keeps growing
    """

    number: np.ndarray
    bits: np.ndarray
    effect: np.ndarray


def situations(polymers, steps=20, most=4000, as_weight=False):
    count = len(polymers)
    number, bits = np.zeros((count, steps + 1), np.int32), np.zeros((count, steps + 1))
    effect = np.zeros(count, np.int32)
    compiled(FAST).count_situations_of_all(
        *packed(polymers, as_weight), steps, most, *map(pointer, (number, bits, effect))
    )
    return Situations(number, bits, effect)


def flip_long_ago(polymers, steps=20, histories=1000, as_weight=False):
    """[polymer, signal, steps back]: how often a flip still changes the readout. A sample, right to about 3 points."""
    difference = np.zeros((len(polymers), 2, steps))
    compiled(FAST).flip_long_ago_in_all(*packed(polymers, as_weight), steps, histories, pointer(difference))
    return difference


def strengths(polymers, steps=6, as_weight=False):
    """For every switch: the bits its two wires carry, and the bits lost when one of them carries something else.

    [polymer, neuron, signal or control]. 0 for neurons that aren't switches: what goes into those is never lost.
    """
    shape = len(polymers), NEURONS, 2
    carried, through = np.zeros(shape), np.zeros(shape)
    compiled(FAST).strengths_of_all(*packed(polymers, as_weight), steps, *map(pointer, (carried, through)))
    return carried, through
