"""Neighboring parts that could become a block."""

from dataclasses import dataclass


@dataclass(eq=False)
class Group:
    """Some parts and what they look like together.

    parts      the parts, in an order that is the same for equal groups
    kind       equal for groups that look alike
    boundary   how many rows can be seen across the boundary: rows inside that are heard outside,
               and rows outside that are heard inside
    """

    parts: list
    kind: str
    boundary: int

    def overlaps(self, other):
        return any(part in other.parts for part in self.parts)
