"""The reachable neurons of a shape that has been placed inside another."""

from .neurons import Neurons
from .reference import Reference


class Ends:
    """What `Shape.add` returns. `ends.y` is a reference to the vertex called y."""

    def __init__(self, name, placed):
        for key, vertex in placed.shape.vertices.items():
            if isinstance(vertex, Neurons):
                setattr(self, key, Reference((name, key), placed.extra_axis + vertex.size))
