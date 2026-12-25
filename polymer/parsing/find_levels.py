"""Find groups that could be a level of a recursion."""

from collections import defaultdict
from itertools import combinations

from .connected_groups import connected_groups
from .sketch import Sketch

FEWEST = 4  # how many groups there are at the bottom of two levels, at least
LARGEST_STEP = 4  # how many parts and smaller levels there can be in a level


def bottom_levels(parts, size, connections):
    """Groups of this many neighbors, sorted into lists of equal ones."""
    alike = defaultdict(list)
    for group in connected_groups(parts, connections.beside, size):
        level = Sketch(group, [], connections).finish(connections)
        alike[level.kind].append(level)
    return [levels for levels in alike.values() if len(levels) >= FEWEST]


def first_levels(bottom, connections):
    """Every way to put some parts around two or more equal groups, sorted into lists of equal ones."""
    sketches = defaultdict(list)
    for sketch in _put_together(bottom, connections):
        sketches[str(sketch.look)].append(sketch)
    levels = defaultdict(list)
    for alike in sketches.values():
        for sketch in alike if len(alike) > 1 else []:
            level = sketch.finish(connections)
            levels[level.kind].append(level)
    return [alike for alike in levels.values() if len(alike) > 1]


def next_levels(levels, connections):
    """Every group that is the same step as these levels, around these levels."""
    found = {}
    for sketch in _put_together(levels, connections, levels[0]):
        if sketch.look == levels[0].look:
            level = sketch.finish(connections)
            if level.kind == levels[0].kind:
                found.setdefault(frozenset(level.parts), level)
    return list(found.values())


def _put_together(levels, connections, like=None):
    """Sketches of levels with some free parts around them. With `like`, only as many and of the same kinds."""
    kinds = sorted(connections.kinds[part] for part in like.own) if like else None
    beside = {level: connections.beside_all(level.parts, kinds) for level in levels}
    near = defaultdict(set)
    for one, other in combinations(levels, 2):
        if not one.overlaps(other) and (beside[one] & beside[other] or connections.are_joined(one.parts, other.parts)):
            near[one].add(other)
            near[other].add(one)

    for number in [len(like.inside)] if like else range(2, LARGEST_STEP):
        for inside in connected_groups(levels, near, number):
            taken = {part for level in inside for part in level.parts}
            if len(taken) < sum(len(level.parts) for level in inside):
                continue
            free = set().union(*(beside[level] for level in inside)) - taken
            for size in [len(like.own)] if like else range(1, LARGEST_STEP - number + 1):
                for own in _choose(free, taken, size, kinds, connections):
                    connections.tries -= 1
                    if connections.tries < 0:
                        return
                    yield Sketch(own, inside, connections)


def _choose(free, taken, size, kinds, connections):
    """Every group of free parts that hangs together with the levels, and that has the right kinds."""
    groups = {frozenset([part]) for part in free}
    for _ in range(size - 1):
        groups = {
            group | {other}
            for group in groups
            for other in (free | connections.beside_all(group, kinds)) - taken - group
        }
    if kinds:
        groups = [group for group in groups if sorted(connections.kinds[part] for part in group) == kinds]
    in_order = [connections.in_order(group) for group in groups]
    return sorted(in_order, key=lambda group: [connections.places[part] for part in group])
