"""List the shapes that a shape is made of."""

from .neurons import Neurons


def shapes_inside(shape):
    """Every different shape used inside, at any depth, the outer ones first."""
    found = []
    waiting = [shape]
    while waiting:
        for vertex in waiting.pop(0).vertices.values():
            if isinstance(vertex, Neurons) or any(vertex.shape is known for known in found):
                continue
            found.append(vertex.shape)
            waiting.append(vertex.shape)
    return found
