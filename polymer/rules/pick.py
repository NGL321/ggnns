"""Pick: each listener hears one sender, chosen at regular steps."""

from dataclasses import dataclass

import numpy as np

from .rule import Rule
from .wires import Wires


@dataclass(frozen=True)
class Pick(Rule):
    """Listener i hears sender start + i * stride. Listeners past either end hear nobody."""

    stride: int
    start: int = 0

    kind = "pick"

    def wires(self, senders, listeners):
        listener = np.arange(listeners)
        sender = self.start + listener * self.stride
        inside = (sender >= 0) & (sender < senders)
        return Wires(listener[inside], sender[inside], number=np.zeros(inside.sum(), dtype=int))

    def number_count(self, senders, listeners):
        return 1

    def __str__(self):
        return f"pick every {self.stride} from {self.start}"


pick = Pick
