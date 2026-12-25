"""What shapes look like without their names."""

from ..building import Neurons
from ..rules import rule_key


def shape_kind(shape):
    """Equal for shapes with the same vertices and cables. The notes don't matter."""
    vertices = [(name, vertex_kind(vertex)) for name, vertex in shape.vertices.items()]
    cables = [(cable_kind(cable), cable.source, cable.target) for cable in shape.cables]
    return str((vertices, cables))


def vertex_kind(vertex):
    if isinstance(vertex, Neurons):
        return str((vertex.size, vertex.response, str(vertex.push), vertex.top, vertex.open))
    plugs = {end: str(reference) for end, reference in vertex.plugs.items()}
    return str((vertex.copies, vertex.own, plugs, str(vertex.weights_from), shape_kind(vertex.shape)))


def cable_kind(cable):
    axes = [(axis.senders, axis.listeners, rule_key(axis.rule, exact=True)) for axis in cable.axes]
    return str((axes, cable.next, cable.describe_fixed()))
