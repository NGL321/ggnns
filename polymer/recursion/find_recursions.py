"""Find shapes that contain themselves."""

from itertools import combinations

from ..building import Neurons, shapes_inside
from .cut import cut, cut_rows
from .is_chain import is_chain
from .port_rules import find_port_rules
from .recursion import Recursion
from .shape_kind import shape_kind


def find_recursions(shape):
    """Every recursion in a shape, the outer ones first.

    A shape is recursive if cutting out the smaller shapes inside it leaves the same thing at
    every level, and if the wires that go from level to level do so in the same way every time.
    It takes at least two such levels to see that. Chains don't count, since they can be cut anywhere.
    """
    found = []
    for outer in [shape, *shapes_inside(shape)]:
        if any(shape_kind(outer) == shape_kind(level) for recursion in found for level in recursion.shapes):
            continue
        cuts = max((_follow([first]) for first in _cuts(outer)), key=len, default=[])
        if len(cuts) > 1 and not is_chain(cuts[-2].step, cuts[-1].step):
            found.append(Recursion(cuts))
    return found


def _cuts(shape):
    """Every way to cut out the vertices that have the same shape inside."""
    alike = {}
    for name, vertex in shape.vertices.items():
        if not isinstance(vertex, Neurons):
            alike.setdefault((shape_kind(vertex.shape), vertex.copies, vertex.own), []).append(name)
    return [cut(shape, names) for names in alike.values()]


def _follow(cuts):
    """These cuts, and as many equal ones inside as there are."""
    inside = cuts[-1].inside
    if inside is None:
        return cuts
    longest = cuts
    for smaller in [*_cuts(inside), *_cuts_through_rows(inside, cuts[-1])]:
        steps = [each.step for each in [*cuts, smaller]]
        if steps[-1].pattern == steps[-2].pattern and find_port_rules(steps) is not None:
            longest = max(longest, _follow([*cuts, smaller]), key=len)
    return longest


def _cuts_through_rows(shape, like):
    """Every way to cut out as many rows of neurons as another cut has holes."""
    rows = [name for name, vertex in shape.vertices.items() if isinstance(vertex, Neurons)]
    if len(shape.vertices) != len(like.shape.vertices):
        return []
    cuts = [cut_rows(shape, list(some), like) for some in combinations(rows, len(like.step.holes))]
    return [found for found in cuts if found]
