"""Hide a part among many neurons, with small random weights between all of them."""

from dataclasses import dataclass

import numpy as np

from research.hiding.part import SOURCES, Part


@dataclass
class Cluttered:
    """The part takes the first places. That makes no difference to a search that looks at sizes only."""

    part: Part
    noise: np.ndarray  # random weights of size 1
    speaks: np.ndarray  # the unit in which each neuron speaks, and 1 for A, B and the push
    hears: np.ndarray  # the unit in which each neuron hears. A straight one hears in the unit in which it speaks

    def wires(self, clutter):
        """With this much clutter, compared with a wire of the part."""
        wires = clutter * self.noise
        inside = self.part.neurons
        wires[:inside, :inside] += self.part.wires[:, :inside]
        wires[:inside, -SOURCES:] += self.part.wires[:, inside:]
        return wires

    def in_its_own_units(self, wires):
        """The matrix as it would be found. The network does the same, but the sizes of its weights have changed."""
        return self.hears[:, None] * wires / self.speaks


def hide_in_clutter(part, neurons, draw):
    def units(count):
        return 10 ** draw.uniform(-1, 1, count).astype(np.float32)

    speaks = units(neurons)
    return Cluttered(
        part=part,
        noise=draw.standard_normal((neurons, neurons + SOURCES), np.float32),
        speaks=np.concatenate([speaks, np.ones(SOURCES, np.float32)]),
        hears=units(neurons) if part.on_off else speaks,
    )
