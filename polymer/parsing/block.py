"""Rows that belong together."""

from dataclasses import dataclass, field


@dataclass(eq=False)
class Block:
    """A part of the network with a boundary around it. Blocks can be inside blocks.

    parts    the rows and blocks inside
    copies   how many copies stand side by side; every row inside holds the neurons of all of
             them, copy after copy. 0 for a single block
    own      True if each copy has its own weights
    parent   the block it is in, or None for the whole network
    names    what the parts are called, once they have names
    shape    the name of its shape, once it has one
    """

    parts: list
    copies: int = 0
    own: bool = False
    parent: object = None
    names: list = field(default_factory=list)
    shape: str = ""

    def __post_init__(self):
        for part in self.parts:
            part.parent = self

    def rows(self):
        """Every row inside, at any depth."""
        return [row for part in self.parts for row in part.rows()]

    def blocks(self):
        """Every block inside, at any depth, the innermost first."""
        found = []
        for part in self.parts:
            if isinstance(part, Block):
                found += [*part.blocks(), part]
        return found

    def copies_around(self):
        """How many copies there are of what's inside, counting the copies of outer blocks too."""
        outside = self.parent.copies_around() if self.parent else 1
        return outside * max(self.copies, 1)

    def fold(self, parts, **details):
        """Move some of the parts into a new block, which takes the place of the first one."""
        place = min(self.parts.index(part) for part in parts)
        block = Block(parts, **details)
        self.parts.insert(place, block)
        self.parts = [part for part in self.parts if part not in parts]
        block.parent = self
        return block

    def unfold(self, block):
        """Take a block away again, and put its parts back in its place."""
        place = self.parts.index(block)
        self.parts[place : place + 1] = block.parts
        for part in block.parts:
            part.parent = self

    def path_to(self, row):
        """The parts to go through to get to a row, ending with the row itself."""
        path = [row]
        while path[0].parent is not self:
            path.insert(0, path[0].parent)
        return path
