"""A cable between two vertices."""

from dataclasses import dataclass

from .describe_fixed import describe_fixed


@dataclass
class Cable:
    """A bundle of wires that follow one rule per axis.

    source   path of the sending vertex
    target   path of the listening vertex
    axes     one Axis per axis
    next     True if it carries the previous step's values
    fixed    weights that are never learned, or None if they are learned
    """

    source: tuple
    target: tuple
    axes: list
    next: bool = False
    fixed: object = None

    @property
    def rules(self):
        return ", ".join(str(axis.rule) for axis in self.axes)

    def describe_fixed(self):
        return describe_fixed(self.fixed)
