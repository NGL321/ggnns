"""Full: everyone to everyone, each wire with its own weight."""

from dataclasses import dataclass

import numpy as np

from .rule import Rule
from .wires import Wires


@dataclass(frozen=True)
class Full(Rule):
    """Every listener hears every sender, and every wire has its own weight."""

    kind = "full"

    def wires(self, senders, listeners):
        listener, sender = np.mgrid[:listeners, :senders].reshape(2, -1)
        return Wires(listener, sender, number=listener * senders + sender)

    def wire_count(self, senders, listeners):
        return senders * listeners

    def number_count(self, senders, listeners):
        return senders * listeners


full = Full()
