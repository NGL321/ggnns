"""The size of a boundary."""


def find_boundary(parts, cables):
    """How many rows can be seen across the boundary around some parts."""
    inside = {row for part in parts for row in part.rows()}
    return len({cable.source for cable in cables if (cable.source in inside) != (cable.target in inside)})
