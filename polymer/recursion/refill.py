"""Put something else into the holes of a shape."""

from dataclasses import replace
from itertools import product

from ..building import Cable, PlacedShape, Shape


def refill(cut, inside, follow):
    """The shape of a cut with another shape in its holes.

    follow   a function that gives, for every port, the paths that it leads to in the new shape
    """
    step = cut.step
    shape = Shape(cut.shape.name)
    for name, vertex in cut.shape.vertices.items():
        if name in step.holes:
            vertex = replace(vertex, shape=inside, plugs={})
        elif isinstance(vertex, PlacedShape):
            vertex = replace(vertex, plugs=dict(vertex.plugs))
        shape.vertices[name] = vertex

    def paths(end):
        if end not in step.ports:
            return [end]
        hole, _ = step.ports[end]
        return [(hole, *path) for path in follow(end)]

    for join in step.joins:
        *_, what = cut.connections[join.first]
        sources, targets = paths(join.source), paths(join.target)
        if isinstance(what, Cable):
            for source, target in product(sources, targets):
                shape.cables.append(replace(what, source=source, target=target))
        elif join.kind == "weights":
            shape.vertices[targets[0][0]].weights_from = replace(what, path=sources[0])
        else:
            for name, end in targets:
                shape.vertices[name].plugs[end] = replace(what, path=sources[0])
    return shape
