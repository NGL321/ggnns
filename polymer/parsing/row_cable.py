"""A cable between two rows."""

from dataclasses import dataclass
from math import prod

from ..building import describe_fixed
from .row import Row


@dataclass(eq=False)
class RowCable:
    """The wires from one row to another, and the rules they follow.

    fixed        the weights if they are never learned, or None
    weight_ids   the weight ID behind each number that the rules use
    """

    source: Row
    target: Row
    axes: list
    next: bool = False
    fixed: object = None
    weight_ids: object = None

    def wire_count(self):
        return prod(axis.wire_count() for axis in self.axes)

    def describe_fixed(self):
        return describe_fixed(self.fixed)
