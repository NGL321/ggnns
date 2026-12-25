"""Find what each part of a parsed shape stands for."""

from .cables_in import cables_in
from .originals import Originals
from .row import Row
from .strip_copies import strip_copies


def find_originals(root, cables):
    """Go through every copy of every block, and note its neurons and weights."""
    originals = Originals()
    _visit(root, cables, originals, prefix="", copy_number=0)
    return originals


def _visit(block, cables, originals, prefix, copy_number):
    """`copy_number` counts through all copies, including those of the blocks around this one."""
    around = block.copies_around()
    for name, part in zip(block.names, block.parts):
        if isinstance(part, Row):
            size = len(part.members) // around
            originals.neurons[prefix + name] = part.members[copy_number * size :][:size]
        elif part.copies:
            for number in range(part.copies):
                _visit(part, cables, originals, f"{prefix}{name}{number}.", copy_number * part.copies + number)
        else:
            _visit(part, cables, originals, f"{prefix}{name}.", copy_number)
    for number, cable in enumerate(cables_in(block, cables)):
        originals.weight_ids[prefix, number] = _weights_of_copy(cable, around, copy_number)


def _weights_of_copy(cable, copies, copy_number):
    """The weight IDs that one copy uses. Copies joined by an `each` rule have their own."""
    left, taken = strip_copies(cable.axes, copies)
    step = 0
    for axis in taken:
        copies //= axis.senders
        place, copy_number = divmod(copy_number, copies)
        if axis.number_count() > 1:
            step = step * axis.senders + place
    size = 1
    for axis in left:
        size *= axis.number_count()
    return cable.weight_ids[step * size :][:size]
