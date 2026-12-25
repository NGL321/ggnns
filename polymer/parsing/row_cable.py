"""A cable between two rows."""

from dataclasses import dataclass
from math import prod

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
        """The fixed weights, if there are few enough to say something about the cable."""
        if self.fixed is None:
            return "learned"
        values = sorted({float(f"{value:.4g}") for value in self.fixed})
        return str(values) if len(values) <= 2 else "fixed"
