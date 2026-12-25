"""Slide: a window of shared weights that moves along the senders. One axis of a convolution."""

from dataclasses import dataclass

import numpy as np

from .rule import Rule
from .wires import Wires


@dataclass(frozen=True)
class Slide(Rule):
    """Each listener hears a window of neighbors, and every window uses the same weights.

    width    how many senders fit in the window
    stride   how far the window moves from one listener to the next
    pad      how far the first window starts before the first sender
    """

    width: int
    stride: int = 1
    pad: int = 0

    kind = "slide"

    def listeners_for(self, senders):
        """How many listeners the window makes room for."""
        return (senders + 2 * self.pad - self.width) // self.stride + 1

    def check(self, senders, listeners):
        room = self.listeners_for(senders)
        if room != listeners:
            raise ValueError(f"{self} turns {senders} senders into {room} listeners, not {listeners}")

    def wires(self, senders, listeners):
        listener, place = np.mgrid[:listeners, : self.width].reshape(2, -1)
        sender = listener * self.stride - self.pad + place
        inside = (sender >= 0) & (sender < senders)
        return Wires(listener[inside], sender[inside], number=place[inside])

    def number_count(self, senders, listeners):
        return self.width

    def __str__(self):
        text = f"slide {self.width}"
        if self.stride > 1:
            text += f" by {self.stride}"
        if self.pad:
            text += f" pad {self.pad}"
        return text


slide = Slide
