"""Ring: a window of shared weights on a row whose two ends are joined."""

from dataclasses import dataclass

import numpy as np

from .rule import Rule
from .wires import Wires


@dataclass(frozen=True)
class Ring(Rule):
    """Each neuron hears the ones around it, and the last one is next to the first.

    Every window uses the same weights, so the row looks the same from every neuron: it has no
    beginning and no end.

    width   how many neurons fit in the window, which is centered on the listener
    """

    width: int

    kind = "ring"

    def check(self, senders, listeners):
        if senders != listeners:
            raise ValueError(f"{self} needs equal sizes, but got {senders} and {listeners}")
        if self.width > senders:
            raise ValueError(f"{self} doesn't fit on {senders} neurons")

    def wires(self, senders, listeners):
        listener, place = np.mgrid[:listeners, : self.width].reshape(2, -1)
        sender = (listener - self.width // 2 + place) % senders
        return Wires(listener, sender, number=place)

    def wire_count(self, senders, listeners):
        return listeners * self.width

    def number_count(self, senders, listeners):
        return self.width

    def __str__(self):
        return f"ring {self.width}"


ring = Ring
