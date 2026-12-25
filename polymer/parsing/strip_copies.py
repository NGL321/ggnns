"""Take copies out of a cable."""

from ..rules import Axis, copy, each


def strip_copies(axes, copies):
    """What a cable looks like inside a single copy, or None if it runs between copies.

    Returns the axes that are left, and the axes that were taken out. For three copies,
    [each 12, full] becomes [each 4, full], and what's taken out is [each 3]: every copy has
    its own weights.
    """
    left, taken = list(axes), []
    while copies > 1:
        if not left or left[0].rule not in (copy, each):
            return None
        size, _, rule = left.pop(0)
        if copies % size == 0:
            taken.append(Axis(size, size, rule))
            copies //= size
        elif size % copies == 0:
            taken.append(Axis(copies, copies, rule))
            left.insert(0, Axis(size // copies, size // copies, rule))
            copies = 1
        else:
            return None
    return left or [Axis(1, 1, copy)], taken
