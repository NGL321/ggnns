"""The builder: a network as vertices joined by cables."""

from math import prod

from ..rules import Axis, full
from .cable import Cable
from .describe import describe
from .ends import Ends
from .neurons import Neurons
from .placed_shape import PlacedShape
from .reference import Reference


class Shape:
    """A network, or a part of one.

    Every method that makes a vertex returns a reference, and cables run between references.
    """

    def __init__(self, name):
        self.name = name
        self.vertices = {}
        self.cables = []

    def open(self, name, *size, top=1.0):
        """Add an open end: a name for whatever gets plugged in.

        An open end that nothing is plugged into becomes a row of plain neurons.
        """
        return self._add_neurons(name, Neurons(size, top=top, open=True))

    def neurons(self, name, *size, response="straight", push=None, top=1.0):
        """Add neurons. See `Neurons` for what the options mean."""
        return self._add_neurons(name, Neurons(size, response, push, top))

    def add(self, name, shape, copies=0, own=False, weights_from=None, **plugs):
        """Place a saved shape inside this one, and return its ends.

        Each extra argument plugs a reference into an open end, as in `x=image`.
        """
        placed = PlacedShape(shape, copies, own, plugs, weights_from)
        for end, reference in plugs.items():
            expected = placed.extra_axis + shape.vertices[end].size
            if reference.size != expected:
                raise ValueError(f"{name}.{end} has size {expected}, but {reference} has size {reference.size}")
        self._add_vertex(name, placed)
        return Ends(name, placed)

    def cable(self, source, target, *rules, next=False, fixed=None):
        """Run a cable, with one rule per axis. With no rules, it is full. Returns `target`."""
        axes = _match_axes(source.size or (1,), target.size or (1,), rules or (full,))
        for axis in axes:
            axis.rule.check(axis.senders, axis.listeners)
        self.cables.append(Cable(source.path, target.path, axes, next, fixed))
        return target

    def low_rank(self, source, target, rank):
        """Join two vertices with full cables through a few plain neurons. Returns `target`."""
        middle = self.neurons(f"{source.path[-1]}_to_{target.path[-1]}", rank)
        self.cable(source, middle)
        return self.cable(middle, target)

    def _add_neurons(self, name, neurons):
        self._add_vertex(name, neurons)
        return Reference((name,), neurons.size)

    def _add_vertex(self, name, vertex):
        if name in self.vertices:
            raise ValueError(f"{self.name} already has a vertex called {name}")
        self.vertices[name] = vertex

    def __str__(self):
        return describe(self)


def _match_axes(senders, listeners, rules):
    """Pair up the sizes and the rules.

    A single rule applies to every axis. A single `full` joins everyone to everyone, so it
    ignores the axes altogether, and the two ends can have different numbers of them.
    """
    if len(rules) == 1:
        if rules[0] == full:
            senders, listeners = (prod(senders),), (prod(listeners),)
        else:
            rules = rules * len(senders)
    if not len(senders) == len(listeners) == len(rules):
        raise ValueError(f"{senders} to {listeners} needs one rule per axis, but got {len(rules)}")
    return [Axis(*axis) for axis in zip(senders, listeners, rules)]
