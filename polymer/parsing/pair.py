"""Two neighboring parts that could become a block."""

from dataclasses import dataclass


@dataclass(eq=False)
class Pair:
    """Two parts and what they look like together.

    parts      the two parts, in an order that is the same for equal pairs
    kind       equal for pairs that look alike, whatever their sizes
    boundary   how many rows can be seen across the boundary: rows inside that are heard outside,
               and rows outside that are heard inside
    """

    parts: list
    kind: str
    boundary: int

    def overlaps(self, other):
        return any(part in other.parts for part in self.parts)
