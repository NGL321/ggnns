"""Tell chains from real recursion."""

from collections import defaultdict
from itertools import product


def is_chain(outer, inner):
    """Whether two levels, one inside the other, are nothing but a string of parts.

    A chain can always be cut in halves, and those in halves again. But that says nothing about
    the chain, since any other cut is as good. In a chain, no part has more than two neighbors.

    outer, inner   the Step of each level
    """
    if inner.hole_kind[0] > 1:
        return False
    beside = defaultdict(set)

    def note(step, around=()):
        for join in step.joins:
            ends = [_parts_behind(step, end, around) for end in (join.source, join.target)]
            for one, other in product(*ends):
                beside[one].add(other)
                beside[other].add(one)

    note(outer)
    for hole in outer.holes:
        note(inner, (hole,))
    return all(len(others - {part}) <= 2 for part, others in beside.items())


def _parts_behind(step, end, around):
    """The parts behind one end of a join. For the inner level, the hole that it is in goes in front."""
    if end not in step.ports:
        return {(*around, end[0])}
    hole, paths = step.ports[end]
    return {(*around, hole)} if around else {(hole, *path[:1]) for path in paths}
