"""Find blocks that are made of smaller versions of themselves."""

from collections import Counter

from ..recursion import find_port_rules, is_chain
from .clear_boundaries import clear_boundaries
from .connections import Connections
from .find_levels import FEWEST, bottom_levels, first_levels, next_levels

LARGEST_BOTTOM = 2  # how many parts there can be at the bottom


def fold_recursions(block, cables):
    """Fold some parts into a block, a few of those blocks into a larger one in the same way, and so on.

    The recursion that covers the most goes first. Returns {block: kind}.
    """
    kinds = {}
    while recursion := _find_best(block, cables):
        kinds |= _fold(block, recursion)
    return kinds


def _find_best(block, cables):
    """The recursion that covers the most parts, as one list of groups per level, the smallest first.

    If several cover the same parts, it's the one with the most levels. It takes at least two
    levels to be a recursion.
    """
    connections = Connections(block, cables)
    best = None
    for size in range(1, LARGEST_BOTTOM + 1):
        found = [
            _grow(levels, connections)
            for bottom in bottom_levels(block.parts, size, connections)
            for levels in first_levels(bottom, connections)
        ]
        found = [recursion for recursion in [best, *found] if recursion and len(recursion) > 1]
        best = max(found, key=lambda recursion: (len(_covered(recursion)), len(recursion)), default=None)
        left = Counter(connections.kinds[part] for part in block.parts if not best or part not in _covered(best))
        if max(left.values(), default=0) < FEWEST:
            break  # a larger bottom couldn't cover more
    return best


def _covered(recursion):
    return {part for level in recursion[-1] for part in level.parts}


def _grow(levels, connections):
    """Put smaller levels inside larger ones for as long as that works."""
    found, steps = [], []
    while levels := clear_boundaries(levels):
        steps.insert(0, levels[0].step)
        if len(steps) == 2 and is_chain(*steps):
            break
        found.append(levels)
        larger = next_levels(levels, connections)
        levels = [level for level in larger if find_port_rules([level.step, *steps]) is not None]
    return found


def _fold(block, recursion):
    """Fold every level, the largest first, but don't put a block around everything there is."""
    kinds, taken = {}, set()
    everything = len(block.parts)
    for levels in reversed(recursion):
        for level in levels:
            if len(level.parts) == everything or not taken.isdisjoint(level.parts):
                continue
            taken.update(level.parts)
            for one, new in level.fold(block).items():
                if len(one.parts) > 1:
                    kinds[new] = f"{one.depth} levels of {one.kind}"
    return kinds
