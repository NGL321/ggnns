"""Each: one to one, each wire with its own weight."""

from dataclasses import dataclass

import numpy as np

from .one_to_one import OneToOne
from .wires import Wires


@dataclass(frozen=True)
class Each(OneToOne):
    """Listener i hears sender i through a weight of its own."""

    kind = "each"

    def wires(self, senders, listeners):
        position = np.arange(senders)
        return Wires(position, position, number=position)

    def number_count(self, senders, listeners):
        return senders


each = Each()
