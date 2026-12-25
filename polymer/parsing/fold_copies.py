"""Find equal blocks that stand side by side."""

from ..rules import each
from .find_home import find_home
from .row import Row
from .strip_copies import strip_copies

CLOSED = 2  # a copy needs this many wires inside for each wire that crosses its boundary


def fold_copies(block, cables):
    """Fold rows into copies, wherever the rows split into equal parts that mostly keep to themselves.

    The largest block goes first, and then its inside gets the same treatment. So copies can
    have copies inside.
    """
    while found := _largest_copies(block, cables):
        copies, rows = found
        inside = _cables_inside(block, rows, cables, copies)
        inner = block.fold(rows, copies=copies, own=_have_own_weights(inside, block, copies))
        fold_copies(inner, cables)


def _largest_copies(block, cables):
    """The number of copies and the rows of the best block to fold, or None."""
    found = []
    rows = [part for part in block.parts if isinstance(part, Row)]
    here = [cable for cable in cables if find_home(cable) is block]
    sizes = {len(row.members) // block.copies_around() for row in rows}
    for copies in range(2, max(sizes, default=0) + 1):
        if not any(size % copies == 0 for size in sizes):
            continue
        for group in _connected(rows, _cables_inside(block, rows, here, copies)):
            if _is_closed(block, group, cables, copies):
                found.append((len(group), copies, group))
    if not found:
        return None
    _, copies, group = max(found, key=lambda one: one[:2])
    return copies, group


def _cables_inside(block, rows, cables, copies):
    """The cables between these rows that stay inside a single copy."""
    total = block.copies_around() * copies
    return [
        cable
        for cable in cables
        if cable.source in rows and cable.target in rows and strip_copies(cable.axes, total) is not None
    ]


def _connected(rows, cables):
    """Sort rows into groups that hang together. Rows without any of the cables are left out."""
    group_of = {}
    for cable in cables:
        one = group_of.get(cable.source, [cable.source])
        other = group_of.get(cable.target, [cable.target])
        joined = one if one is other or cable.source is cable.target else one + other
        for row in joined:
            group_of[row] = joined
    groups = {id(group): group for group in group_of.values()}
    return [sorted(group, key=rows.index) for group in groups.values()]


def _is_closed(block, rows, cables, copies):
    """Whether there is more than one row, and much more going on inside a copy than across its boundary."""
    if len(rows) < 2:
        return False
    inside = _cables_inside(block, rows, cables, copies)
    across = [cable for cable in cables if (cable.source in rows or cable.target in rows) and cable not in inside]
    return _wires(inside) >= CLOSED * _wires(across)


def _wires(cables):
    return sum(cable.wire_count() for cable in cables)


def _have_own_weights(cables, block, copies):
    """Whether any learned weights differ from copy to copy."""
    for cable in cables:
        inside, _ = strip_copies(cable.axes, block.copies_around())
        _, taken = strip_copies(inside, copies)
        if cable.fixed is None and any(axis.rule == each for axis in taken):
            return True
    return False
