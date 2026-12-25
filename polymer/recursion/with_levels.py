"""Change how deep a network goes."""

from .cut import cut
from .find_recursions import find_recursions
from .refill import refill
from .shape_kind import shape_kind


def with_levels(shape, levels):
    """The same network with another number of levels, as a new shape.

    This works on the first recursion that `find_recursions` finds, which has to be the whole
    shape or directly inside it. New learned weights start fresh. New fixed weights are copies
    of those at the largest level.
    """
    found = find_recursions(shape)
    if not found:
        raise ValueError(f"{shape.name} has no recursion in it")
    recursion = found[0]
    largest = recursion.cuts[0]
    if largest.shape is shape:
        return recursion.at(levels)
    kind = shape_kind(largest.shape)
    holes = [name for name, vertex in shape.vertices.items() if _is_inside(vertex, kind)]
    if not holes:
        raise ValueError(f"the recursion is deeper inside {shape.name}; use find_recursions(...)[0].at(levels)")
    around = cut(shape, holes)
    rules = {port: _find_rule(paths, largest.step) for port, (_, paths) in around.step.ports.items()}

    def follow(port):
        """The port that goes from the outside into the largest level, now with another number of levels."""
        own, deeper = rules[port]
        names = recursion.cuts[max(recursion.levels - levels, 0)].step
        paths = [(names.order[place], *rest) for place, rest in own]
        for number, inner_port in deeper.items():
            paths += [(names.holes[number], *path) for path in recursion.follow(inner_port, levels - 1)]
        return paths

    if levels < 1:
        raise ValueError("a network needs at least 1 level")
    return refill(around, recursion.at(levels), follow)


def _is_inside(vertex, kind):
    return hasattr(vertex, "shape") and shape_kind(vertex.shape) == kind


def _find_rule(paths, step):
    """How a port of the largest level is made of its own parts and of the ports of the next level."""
    own, deeper = step.split(paths)
    rule = {}
    for number, rest in deeper.items():
        ports = [port for port, (_, inside) in step.ports.items() if inside == rest]
        if not ports:
            raise ValueError("some wires go into the recursion in a way that doesn't follow its levels")
        rule[number] = ports[0]
    return sorted(own), rule
