"""Copy: one to one, all through one shared weight."""

from dataclasses import dataclass

import numpy as np

from .one_to_one import OneToOne
from .wires import Wires


@dataclass(frozen=True)
class Copy(OneToOne):
    """Listener i hears sender i, and all the wires share one weight."""

    kind = "copy"

    def wires(self, senders, listeners):
        position = np.arange(senders)
        return Wires(position, position, number=np.zeros_like(position))

    def number_count(self, senders, listeners):
        return 1


copy = Copy()
