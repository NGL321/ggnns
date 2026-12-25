"""Some neurons of a flat graph, in order."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Bundle:
    """One or more stretches of neuron positions, each a `range`.

    Neurons that belong together aren't always side by side: the same end of several
    copies is one stretch per copy.
    """

    stretches: tuple

    @classmethod
    def join(cls, bundles):
        """Put bundles end to end."""
        return cls(tuple(stretch for bundle in bundles for stretch in bundle.stretches))

    def part(self, start, stop):
        """The neurons from place `start` up to place `stop`, as a smaller bundle."""
        chosen = []
        for stretch in self.stretches:
            piece = stretch[max(start, 0) : max(stop, 0)]
            if piece:
                chosen.append(piece)
            start -= len(stretch)
            stop -= len(stretch)
        return Bundle(tuple(chosen))

    def split(self, count):
        """Cut into `count` equal bundles."""
        size = len(self) // count
        return [self.part(size * i, size * (i + 1)) for i in range(count)]

    def positions(self):
        """Every neuron position, as an array."""
        return np.concatenate([np.arange(s.start, s.stop) for s in self.stretches])

    def __len__(self):
        return sum(len(stretch) for stretch in self.stretches)
