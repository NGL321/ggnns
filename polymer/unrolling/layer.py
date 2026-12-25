"""One row of neurons in a blueprint."""

from dataclasses import dataclass
from math import prod

import numpy as np


@dataclass
class Layer:
    """Neurons that share a response and sit side by side in the flat graph.

    name       full name, such as "cell0.k"
    group      number of the group it belongs to, or None
    size       neurons along each axis
    response   what each neuron does with its total
    top        the largest signal a neuron is expected to send
    first      position of its first neuron
    push_ids   weight IDs of the constant inputs, spread evenly over the neurons, or None
    names      the neurons' own names, if they don't follow from the layer's name
    note       anything extra to show beside it
    """

    name: str
    group: int
    size: tuple
    response: str
    top: float
    first: int
    push_ids: object = None
    names: list = None
    note: str = ""

    def __len__(self):
        return prod(self.size)

    def neuron_names(self):
        if self.names is not None:
            return self.names
        if not self.size:
            return [self.name]
        return [f"{self.name}[{','.join(map(str, place))}]" for place in np.ndindex(*self.size)]

    def pushes(self):
        """The weight ID of each neuron's constant input, or -1 for none."""
        if self.push_ids is None:
            return np.full(len(self), -1)
        return np.repeat(self.push_ids, len(self) // len(self.push_ids))
