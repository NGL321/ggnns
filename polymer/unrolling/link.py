"""One cable in a blueprint."""

from dataclasses import dataclass
from math import prod

import numpy as np

from ..rules import combine
from .bundle import Bundle


@dataclass
class Link:
    """A cable whose two ends are actual neurons.

    source, target   the neurons at each end, as bundles
    axes             one rule per axis
    weight_ids       the weight behind each number that the rules use
    next             True if it carries the previous step's values
    sets_weights     True if the senders stand in for weights
    origin           which cable of which shape it came from, as (prefix of the shape, number of the cable)
    """

    source: Bundle
    target: Bundle
    axes: list
    weight_ids: object
    next: bool = False
    sets_weights: bool = False
    origin: tuple = None

    def wire_count(self):
        return prod(axis.wire_count() for axis in self.axes)

    def wires(self):
        """Sender, listener, weight ID and `next` for every wire."""
        wires = combine(self.axes)
        return (
            self.source.positions()[wires.sender],
            self.target.positions()[wires.listener],
            np.asarray(self.weight_ids)[wires.number],
            np.full(len(wires.sender), self.next),
        )
