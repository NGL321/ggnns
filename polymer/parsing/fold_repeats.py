"""Find blocks that appear more than once."""

from collections import defaultdict

from ..rules import rule_key
from .clear_boundaries import clear_boundaries
from .find_boundary import find_boundary
from .find_home import find_home
from .group import Group
from .row import Row


def fold_repeats(block, cables, known):
    """Fold neighbors that keep appearing together, again and again, so blocks grow step by step.

    Sizes don't have to match: two blocks are alike if the same kinds of neurons are joined by
    the same kinds of cables. `known` is {block: kind} for blocks that are there already. Returns
    the same for the new ones.
    """
    kinds = {}
    while pairs := _most_common(_find_pairs(block, cables, known | kinds)):
        for pair in pairs:
            kinds[block.fold(pair.parts)] = pair.kind
    return kinds


def _most_common(pairs):
    """All pairs of the kind to fold next, or an empty list if nothing repeats."""
    by_kind = defaultdict(list)
    for pair in pairs:
        by_kind[pair.kind].append(pair)
    groups = [clear_boundaries(alike) for alike in by_kind.values()]
    groups = [alike for alike in groups if len(alike) > 1]
    if not groups:
        return []
    return max(groups, key=lambda alike: (len(alike), -sum(pair.boundary for pair in alike)))


def _find_pairs(block, cables, kinds):
    """Every two parts of the block that are joined by a cable."""
    between = defaultdict(list)
    loops = defaultdict(list)
    listeners = {cable.target for cable in cables}
    for cable in cables:
        if find_home(cable) is not block:
            continue
        source, target = block.path_to(cable.source), block.path_to(cable.target)
        if source[0] is target[0]:
            loops[source[0]].append(_cable_kind(cable, source, target))
        else:
            between[source[0], target[0]].append(_cable_kind(cable, source, target))

    def kind_of(part):
        if isinstance(part, Row):
            neurons = part.neurons
            return str(
                (neurons.response, neurons.push is not None, neurons.top, part in listeners, sorted(loops[part]))
            )
        return f"{kinds.get(part, id(part))} {sorted(loops[part])}"

    def pair_kind(one, other):
        there, back = sorted(between.get((one, other), [])), sorted(between.get((other, one), []))
        return str((kind_of(one), kind_of(other), there, back))

    pairs = []
    for one, other in {tuple(sorted(ends, key=block.parts.index)) for ends in list(between)}:
        kind, parts = min(
            (pair_kind(one, other), [one, other]), (pair_kind(other, one), [other, one]), key=lambda x: x[0]
        )
        pairs.append(Group(parts, kind, find_boundary(parts, cables)))
    return sorted(pairs, key=lambda pair: min(block.parts.index(part) for part in pair.parts))


def _cable_kind(cable, source, target):
    """The kinds of rules and where the cable ends inside its two parts, but no sizes."""

    def place(path):
        return [outer.parts.index(inner) for outer, inner in zip(path, path[1:])]

    rules = [rule_key(axis.rule, exact=False) for axis in cable.axes]
    return str((place(source), place(target), rules, cable.next, cable.describe_fixed()))
