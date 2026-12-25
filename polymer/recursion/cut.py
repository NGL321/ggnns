"""Cut holes into a shape."""

from dataclasses import dataclass
from math import prod

from ..building import Neurons
from .shape_kind import cable_kind, vertex_kind
from .step import Step


@dataclass
class Cut:
    """A shape and the step that's left of it after cutting out what's inside some of its vertices.

    connections   [(kind, path of one end, path of the other, the cable or reference)]
    """

    shape: object
    step: Step
    connections: list

    @property
    def inside(self):
        """The shape in the holes, or None if they are plain neurons."""
        vertex = self.shape.vertices[self.step.holes[0]]
        return None if isinstance(vertex, Neurons) else vertex.shape


def cut(shape, holes):
    """Cut out some vertices that have the same shape inside."""
    vertex = shape.vertices[holes[0]]
    return _cut(shape, holes, (vertex.copies, vertex.own), _connections(shape))


def cut_rows(shape, rows, like):
    """Cut out rows of neurons, which can take the place of the smallest shape in another cut.

    A row is one unit there, or as many copies of a single neuron as it is long. If the rows are
    neither, this returns None. Cables from a row to itself belong to what's cut out.
    """
    copies, _ = like.step.hole_kind
    if copies and any(prod(shape.vertices[row].size) != copies for row in rows):
        return None
    connections = _connections(shape)
    if not copies:
        loops = [[kind for kind, *ends, _ in connections if ends == [(row,), (row,)]] for row in rows]
        looks = {str((vertex_kind(shape.vertices[row]), sorted(some))) for row, some in zip(rows, loops)}
        if len(looks) > 1:
            return None
        connections = [one for one in connections if not (one[1] == one[2] and one[1][0] in rows)]
    return _cut(shape, rows, like.step.hole_kind, connections)


def _cut(shape, holes, hole_kind, connections):
    kinds = {name: vertex_kind(vertex) for name, vertex in shape.vertices.items() if name not in holes}
    return Cut(shape, Step(kinds, holes, hole_kind, [one[:3] for one in connections]), connections)


def _connections(shape):
    """Everything that joins two vertices: cables, plugs, and weights that come from neurons."""
    found = [(cable_kind(cable), cable.source, cable.target, cable) for cable in shape.cables]
    for name, vertex in shape.vertices.items():
        if isinstance(vertex, Neurons):
            continue
        for end, reference in vertex.plugs.items():
            found.append(("plug", reference.path, (name, end), reference))
        if vertex.weights_from:
            found.append(("weights", vertex.weights_from.path, (name,), vertex.weights_from))
    return found
