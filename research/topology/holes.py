"""The holes of a standard form: how many, which follow the arrows, and what you pick up on the way round."""

from itertools import permutations, product
from math import prod

from research.given import OUTSIDE
from research.topology.standard_form import WIRE


def count_holes(form):
    """How many independent ways there are to walk in a circle, no matter where the arrows point."""
    if form == WIRE:
        return 0
    points, wires = form
    outside = {source for source, *_ in wires if source >= len(points)}
    return _strands(wires) - len(points) - len(outside) + 1


def linked_loops(form):
    """Groups of neurons that all reach each other: [(neurons, their wires, number of independent loops)].

    Loops that share a neuron are in one group, and loops that are apart are in groups of their own.
    """
    if form == WIRE:
        return []
    points, wires = form
    reach = _reach(len(points), wires)
    groups, seen = [], set()
    for point in range(len(points)):
        group = {other for other in range(len(points)) if other in reach[point] and point in reach[other]}
        inside = [wire for wire in wires if wire[0] in group and wire[1] in group]
        if inside and not group & seen:
            groups.append((sorted(group), inside, _strands(inside) - len(group) + 1))
        seen |= group
    return groups


def loops_around(group, wires):
    """Every loop in a group that passes each neuron at most once, as (delay, sign). A control flips the sign."""
    strands = {}
    for source, listener, role, delays in wires:
        for delay, weight in delays:
            sign = (1 if weight > 0 else -1) * (-1 if role == "control" else 1)
            strands.setdefault((source, listener), []).extend([(delay, sign)] * abs(weight))
    found = []
    for size in range(1, len(group) + 1):
        for path in permutations(group, size):
            hops = list(zip(path, (*path[1:], path[0])))
            if path[0] == min(path) and all(hop in strands for hop in hops):
                for choice in product(*(strands[hop] for hop in hops)):
                    found.append((sum(delay for delay, _ in choice), prod(sign for _, sign in choice)))
    return tuple(sorted(found))


def only_hole(form):
    """("loop" or "routes", delay, sign) for a form with exactly one hole."""
    for group, wires, _ in linked_loops(form):
        return ("loop", *loops_around(group, wires)[0])
    delays = _double_wire(form)[3]
    if len(delays) == 1:
        return "routes", 0, 1
    (first, one), (second, other) = delays
    return "routes", second - first, one * other


def only_concerns_the_push(form):
    """Whether the only hole is between two routes of the steady push, so that no tap ever goes through it."""
    return not linked_loops(form) and _double_wire(form)[0] == len(form[0]) + OUTSIDE.index("on")


def _double_wire(form):
    """With one hole and no loop, it is between two wires that join the same points."""
    return next(wire for wire in form[1] if _strands([wire]) == 2)


def _strands(wires):
    return sum(abs(weight) for *_, delays in wires for _, weight in delays)


def _reach(size, wires):
    reach = [{point} for point in range(size)]
    for _ in range(size):
        for source, listener, *_ in wires:
            if source < size:
                for one in reach:
                    if source in one:
                        one.add(listener)
    return reach
