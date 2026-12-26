"""A small network that gets hidden."""

from dataclasses import dataclass

import numpy as np

SOURCES = 3  # A, B and the steady push
LEVEL = 0.5  # an on/off neuron is on if what it hears adds up to more than this


@dataclass(frozen=True)
class Part:
    """Rows hear and columns send. The last three columns are A, B and the push. The first neuron is read out."""

    name: str
    wires: np.ndarray
    on_off: bool

    @property
    def neurons(self):
        return len(self.wires)

    def respond(self, heard):
        return (heard > LEVEL).astype(heard.dtype) if self.on_off else heard
