"""A shape that contains itself."""

from dataclasses import replace
from functools import cached_property

from ..building import Neurons, Shape
from .name_level import name_level
from .port_rules import find_port_rules
from .refill import refill


class Recursion:
    """The rule behind a shape that is made of smaller versions of itself.

    cuts     one Cut per level, the largest first; each one has the next one in its holes
    base     the shape at the bottom, in the holes of the last cut
    levels   how many levels there are above the base
    """

    def __init__(self, cuts):
        self.cuts = cuts
        self.levels = len(cuts)

    @property
    def shapes(self):
        """The shape of every level, the largest first, without the base."""
        return [cut.shape for cut in self.cuts]

    @property
    def holes(self):
        """How many smaller levels there are in each level."""
        step = self.cuts[0].step
        return len(step.holes) * max(step.hole_kind[0], 1)

    @cached_property
    def port_rules(self):
        return find_port_rules([cut.step for cut in self.cuts])

    @cached_property
    def base(self):
        if self.cuts[-1].inside:
            return self.cuts[-1].inside
        copies, _ = self.cuts[-1].step.hole_kind
        row = self.cuts[-1].step.holes[0]
        neurons = self.cuts[-1].shape.vertices[row]
        shape = Shape(name_level(self.shapes[-1].name, 0))
        shape.vertices[row] = replace(neurons, size=() if copies else neurons.size, note="")
        if not copies:
            shape.cables = [cable for cable in self.shapes[-1].cables if cable.source == cable.target == (row,)]
        return shape

    def at(self, level):
        """The same rule with another number of levels, as a shape. Level 0 is the base.

        Fixed weights are copied from the largest level that's there.
        """
        if level < 0:
            raise ValueError("there are no levels below 0")
        if level == 0:
            return self.base
        if level <= self.levels:
            return self.shapes[-level]
        shape = refill(self.cuts[0], self.at(level - 1), lambda port: self.follow(port, level - 1))
        shape.name = name_level(self.shapes[0].name, level)
        return shape

    def follow(self, port, level):
        """Every path that a port leads to in the shape of a level, going through as many levels as it takes."""
        if level == 0:
            _, paths = self.cuts[-1].step.ports[port]
            return sorted(paths)
        step = self.cuts[max(self.levels - level, 0)].step
        own, deeper = self.port_rules[port]
        paths = [(step.order[place], *rest) for place, rest in own]
        for number, inner_port in deeper.items():
            paths += [(step.holes[number], *path) for path in self.follow(inner_port, level - 1)]
        return paths

    def __str__(self):
        base = "single neurons" if self._ends_in_neurons() else self.base.name
        return f"{self.levels} levels, each with {self.holes} of the next inside, down to {base}"

    def _ends_in_neurons(self):
        vertices = list(self.base.vertices.values())
        return len(vertices) == 1 and isinstance(vertices[0], Neurons) and vertices[0].size == ()
