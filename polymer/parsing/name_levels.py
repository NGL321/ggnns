"""Name the levels of a recursion after each other."""

import re

from ..building import shapes_inside
from .letters import letters


def name_levels(shape, recursions):
    """Rename blocks so that a recursion is a single letter: A level 0, A level 1, A level 2, ...

    The letters of all blocks stay in order, without gaps.
    """
    inside = shapes_inside(shape)
    levels = {}
    for number, recursion in enumerate(recursions):
        for level, one in enumerate([recursion.base, *reversed(recursion.shapes)]):
            levels.setdefault(one.name, (number, level))

    taken, names = {}, {}
    for name in sorted({one.name for one in inside}, key=lambda name: (len(_letter(name)), name)):
        group, level = levels.get(name, (_letter(name), None))
        letter = taken.setdefault(group, letters(len(taken)))
        names[name] = letter + name[len(_letter(name)) :] if level is None else f"{letter} level {level}"
    for one in inside:
        one.name = names[one.name]


def _letter(name):
    return re.match("[A-Z]*", name)[0]
