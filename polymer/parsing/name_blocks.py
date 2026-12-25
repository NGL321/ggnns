"""Give names to the blocks that parsing finds."""

from collections import defaultdict
from string import ascii_uppercase

from .find_home import find_home
from .make_unique import make_unique
from .name_parts import name_parts
from .row import Row
from .rule_key import rule_key
from .strip_copies import strip_copies


def name_blocks(root, cables, flat):
    """Name every block's shape, and the parts inside.

    Blocks that are alike share a letter: A, B, C, ... If their sizes differ, the sizes follow,
    as in "A 64-32" and "A 32-16".
    """
    alike = defaultdict(list)
    for block in root.blocks():
        alike[_signature(block, cables, exact=False)].append(block)
    for number, blocks in enumerate(alike.values()):
        _put_parts_in_order(blocks)
        _name_parts_alike(blocks, flat)
        _name_shapes(_letters(number), blocks, cables)
    _put_parts_in_order([root])
    root.names = name_parts(root, flat)


def _signature(block, cables, exact):
    """Equal for blocks that are alike, or, with `exact`, for blocks whose sizes are equal too."""

    def describe(part):
        if isinstance(part, Row):
            neurons = part.neurons
            size = len(part.members) // block.copies_around() if exact else ""
            return neurons.response, str(neurons.push) if exact else neurons.push is not None, neurons.top, size
        return part.copies if exact else part.copies > 0, part.own, _signature(part, cables, exact)

    inside = []
    for cable in cables:
        if find_home(cable) is not block:
            continue
        ends = [_places(block, row) for row in (cable.source, cable.target)]
        axes, _ = strip_copies(cable.axes, block.copies_around())
        rules = [rule_key(axis.rule, exact) for axis in axes]
        inside.append(str((ends, rules, cable.next, cable.describe_fixed())))
    return str(([describe(part) for part in block.parts], sorted(inside)))


def _places(block, row):
    path = [block, *block.path_to(row)]
    return [outer.parts.index(inner) for outer, inner in zip(path, path[1:])]


def _put_parts_in_order(blocks):
    """Sort the parts by where the first block's neurons are, in the same way for every block."""
    first = blocks[0]
    order = sorted(range(len(first.parts)), key=lambda place: min(row.members[0] for row in first.parts[place].rows()))
    for block in blocks:
        block.parts = [block.parts[place] for place in order]


def _name_parts_alike(blocks, flat):
    """Name the parts after their neurons if all the blocks agree on a name. Otherwise, use a, b, c, ..."""
    suggestions = zip(*(name_parts(block, flat) for block in blocks))
    names = [
        options[0] if len(set(options)) == 1 else _letters(place).lower() for place, options in enumerate(suggestions)
    ]
    for block in blocks:
        block.names = make_unique(block.parts, names)


def _name_shapes(letter, blocks, cables):
    exact = defaultdict(list)
    for block in blocks:
        exact[_signature(block, cables, exact=True)].append(block)
    taken = set()
    for same in exact.values():
        name = letter if len(exact) == 1 else f"{letter} {_sizes(same[0])}"
        while name in taken:
            name += "'"
        taken.add(name)
        for block in same:
            block.shape = name


def _sizes(block):
    """The sizes of the rows inside, leaving out repeats, as in "64-32"."""
    sizes = [len(row.members) // row.parent.copies_around() for row in block.rows()]
    return "-".join(str(size) for size, before in zip(sizes, [None, *sizes]) if size != before)


def _letters(number):
    """A, B, ..., Z, AA, AB, ..."""
    letters = ""
    number += 1
    while number:
        number, place = divmod(number - 1, 26)
        letters = ascii_uppercase[place] + letters
    return letters
