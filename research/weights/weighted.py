"""Polymers whose wires have any strength.

A control closes its switch while it's high enough. With whole numbers, it makes no difference where that begins, as long
as it's between 0 and 1. With other numbers it does: right above 0, the smallest leftover closes the switch, and at 1/2,
small errors don't matter.
"""

from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

from research.compiled import compiled, pointer
from research.given import STRONG, weights

FAST = Path(__file__).parent / "fast"
NEURONS = 6  # as in fast/weighted.h
HALFWAY = 0.5
RIGHT_ABOVE_0 = 1e-9  # not 0 itself, because sums of fractions are rounded


@dataclass(frozen=True)
class Weighted:
    """Many polymers side by side. Rows hear and columns send. After the neurons come A, B and the steady push.

    neurons   how many each of them has
    weights   [polymer, listener, source]
    switches  [polymer, neuron]: which of them are switches
    closes    [polymer, listener, source]: above which value a control closes its switch. Infinite for all other wires
    wires     [polymer, listener, source]: wires between monomers and from signals, whose strength can change
    inside    [polymer, listener, source]: the loop of a keeper and the turn of a turner
    """

    neurons: np.ndarray
    weights: np.ndarray
    switches: np.ndarray
    closes: np.ndarray
    wires: np.ndarray
    inside: np.ndarray

    def __len__(self):
        return len(self.neurons)

    def with_weights(self, changed):
        return replace(self, weights=np.ascontiguousarray(changed, float))

    def some(self, places):
        return Weighted(*(getattr(self, name)[places] for name in self.__dataclass_fields__))

    def packed(self):
        """The first arguments of every C function that takes such polymers."""
        kept = [
            np.ascontiguousarray(one)
            for one in (self.neurons, self.weights, self.switches.astype(np.int32), self.closes)
        ]
        return len(self), *map(_kept_alive, kept)

    def run(self, a, b):
        """What each of them says at every step. The atlas tests its polymers with a bench that has the same method."""
        said = np.zeros((len(self), len(a)))
        a, b = np.ascontiguousarray(a, float), np.ascontiguousarray(b, float)
        compiled(FAST / "run.c").run_all(*self.packed(), len(a), pointer(a), pointer(b), pointer(said))
        return said


def _kept_alive(array):
    found = pointer(array)
    found.array = array  # C only gets an address, so the array has to stay for as long as that is around
    return found


def weighted(polymers, closes=HALFWAY):
    """The polymers as they are: every strength is 1. A control closes its switch when it's above `closes`."""
    count = len(polymers)
    neurons, matrices = np.zeros(count, np.int32), np.zeros((count, NEURONS, NEURONS + 3))
    switches = np.zeros((count, NEURONS), bool)
    inside = np.zeros((count, NEURONS, NEURONS + 3), bool)
    for place, polymer in enumerate(polymers):
        matrix, is_switch = weights(polymer)
        size = neurons[place] = len(is_switch)
        matrices[place, :size, :size], matrices[place, :size, NEURONS:] = matrix[:, :size], matrix[:, size:]
        switches[place, :size] = is_switch
        first = 0
        for kind in polymer.kinds:
            if kind == "keeper":
                inside[place, first, first] = True
            if kind == "turner":
                inside[place, first, first + 1] = inside[place, first + 1, first] = True
            first += 2 if kind == "turner" else 1
    controls = switches[:, :, None] & (matrices == -STRONG)
    matrices[controls] = 0
    return Weighted(neurons, matrices, switches, np.where(controls, closes, np.inf), (matrices != 0) & ~inside, inside)


def sizes(shape, spread, random):
    """Random factors. A spread of 0.05 means off by up to 5%, and a spread of 3 means anything between 1/3 and 3."""
    if spread < 1:
        return random.uniform(1 - spread, 1 + spread, shape)
    return np.exp(random.uniform(-np.log(spread), np.log(spread), shape))


def drawn(bench, spread, random, built_in=True):
    """The same wires and signs with random strengths. `built_in`: keepers and turners are exact."""
    factor = sizes(bench.weights.shape, spread, random)
    if built_in:
        factor[bench.inside] = 1
    return bench.with_weights(bench.weights * factor)
