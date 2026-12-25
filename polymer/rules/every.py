"""Every: everyone to everyone, all through one shared weight."""

from dataclasses import dataclass

import numpy as np

from .rule import Rule
from .wires import Wires


@dataclass(frozen=True)
class Every(Rule):
    """Every listener hears every sender, and all the wires share one weight."""

    kind = "every"

    def wires(self, senders, listeners):
        listener, sender = np.mgrid[:listeners, :senders].reshape(2, -1)
        return Wires(listener, sender, number=np.zeros_like(listener))

    def wire_count(self, senders, listeners):
        return senders * listeners

    def number_count(self, senders, listeners):
        return 1


every = Every()
