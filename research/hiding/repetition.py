"""Hide a part by rolling it out: one layer for each step, each with its neurons in another order."""

from dataclasses import dataclass

import numpy as np

from research.hiding.part import SOURCES, Part


@dataclass
class RolledOut:
    """layers  copies × neurons × (neurons + 3). Rows are neurons of this layer, columns those of the layer before
    order   for each layer, which place every neuron of the part has. The answer is read from the last layer
    """

    part: Part
    layers: np.ndarray
    order: np.ndarray

    @property
    def readout(self):
        return self.order[-1, 0]

    def answers(self, heard):
        """What it says at the end. Every layer hears A and B of its own step, as many steps as there are layers."""
        values = np.zeros((len(heard), self.layers.shape[1]))
        for layer, now in zip(self.layers, heard.transpose(1, 0, 2)):
            values = self.part.respond(np.concatenate([values, now], axis=1) @ layer.T)
        return values[:, self.readout]


def roll_out(parts, neurons, clutter, draw):
    """One part for each layer. If it's always the same one, this is a loop rolled out."""
    layers = clutter * draw.standard_normal((len(parts), neurons, neurons + SOURCES))
    order = np.array([draw.permutation(neurons) for _ in parts])
    for number, part in enumerate(parts):
        inside, here = part.neurons, order[number]
        before = order[number - 1] if number else draw.permutation(neurons)  # nobody speaks before the first layer
        layers[number][np.ix_(here[:inside], before[:inside])] += part.wires[:, :inside]
        layers[number][here[:inside], neurons:] += part.wires[:, inside:]
    return RolledOut(parts[-1], layers, order)
