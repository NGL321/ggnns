"""Name the parts of a block after their neurons."""

import re
from os.path import commonprefix

from .make_unique import make_unique
from .row import Row


def name_parts(block, flat):
    """One name per part.

    The names come from the neurons, without whatever they all have in common. In a block with
    the neurons cell0.a[0], cell0.a[1] and cell0.k, the parts are called a and k. A part that
    is a block of its own is called by what its neurons have in common.
    """
    around = _common_path(block, flat) if block.parent else []
    names = []
    for part in block.parts:
        name = _name_row(part, flat, around) if isinstance(part, Row) else _name_block(part, flat, around)
        names.append(name)
    return make_unique(block.parts, names)


def _path(row, flat):
    """The dotted name of a row in the first copy: cell0.gate.b[2] gives [cell0, gate, b]."""
    return flat.names[row.members[0]].split("[")[0].split(".")


def _common_path(block, flat):
    return commonprefix([_path(row, flat)[:-1] for row in block.rows()])


def _name_row(row, flat, around):
    bases = {flat.names[neuron].split("[")[0] for neuron in _first_copy(row)}
    path = _path(row, flat)[len(around) :]
    if row.parent.parent and not around:
        path = path[-1:]
    if len(bases) > 1:
        path[0] = re.sub(r"\d+", "*", path[0], count=1)
    return ".".join(path)


def _first_copy(row):
    return row.members[: len(row.members) // row.parent.copies_around()]


def _name_block(block, flat, around):
    path = _common_path(block, flat)[len(around) :]
    if not path:
        first, *_, last = [_path(row, flat)[-1] for row in block.rows()]
        return f"{first}+{last}"
    name = ".".join(path)
    return re.sub(r"\d+$", "", name) or name if block.copies else name
