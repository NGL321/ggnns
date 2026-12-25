"""Shape to blueprint."""

from ..parsing.parsed_shape import ParsedShape
from .expand_parsed import expand_parsed
from .expansion import Expansion


def expand(shape):
    """The blueprint of a shape: all of its layers and cables, before the wires are written out."""
    if isinstance(shape, ParsedShape):
        return expand_parsed(shape)
    return Expansion(shape).blueprint
