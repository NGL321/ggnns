"""One placed shape in a blueprint."""

from dataclasses import dataclass


@dataclass
class Group:
    """Layers that came from the same placed shape.

    name     what the vertex is called
    shape    the name of the shape inside
    parent   number of the group around it, or None
    copies   how many copies it holds; each copy is a group of its own. 0 for a single shape
    shared   True if the copies share their weights
    """

    name: str
    shape: str
    parent: int = None
    copies: int = 0
    shared: bool = False
