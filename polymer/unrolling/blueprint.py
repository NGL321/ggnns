"""A network halfway between a shape and a flat graph."""

from dataclasses import dataclass, field
from math import prod

from .bundle import Bundle
from .group import Group
from .layer import Layer
from .link import Link
from .weight_block import WeightBlock


@dataclass
class Blueprint:
    """Every layer, cable and weight has its place, but no wires are written out yet.

    It stays small however large the network is, so counting and drawing start from here.
    """

    layers: list = field(default_factory=list)
    links: list = field(default_factory=list)
    groups: list = field(default_factory=list)
    weights: list = field(default_factory=list)
    neuron_count: int = 0
    weight_count: int = 0

    def add_layer(self, name, group, size, response, top=1.0, **details):
        """Add a row of neurons, and return them as a bundle."""
        first = self.neuron_count
        self.neuron_count += prod(size)
        self.layers.append(Layer(name, group, size, response, top, first, **details))
        return Bundle((range(first, self.neuron_count),))

    def add_link(self, source, target, axes, weight_ids, **details):
        """Run a cable between two bundles."""
        self.links.append(Link(source, target, axes, weight_ids, **details))

    def add_group(self, name, shape, parent=None, **details):
        """Add a group, and return its number."""
        self.groups.append(Group(name, shape, parent, **details))
        return len(self.groups) - 1

    def add_weights(self, count, **details):
        """Add weights, and return their IDs."""
        first = self.weight_count
        self.weight_count += count
        self.weights.append(WeightBlock(count, **details))
        return range(first, self.weight_count)
