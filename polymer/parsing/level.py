"""One level of a recursion, before anything is folded."""

from dataclasses import dataclass

from .group import Group


@dataclass(eq=False)
class Level(Group):
    """A group that is made of a few parts and of smaller levels.

    parts    all its parts, those of the smaller levels too
    own      the parts that this level adds
    inside   the smaller levels; none at the bottom
    step     what this level looks like without the smaller ones
    look     what it looked like as a Sketch
    """

    own: list
    inside: list
    step: object
    look: tuple

    @property
    def depth(self):
        """How many levels there are above the bottom."""
        return 1 + max(level.depth for level in self.inside) if self.inside else 0

    def path_to(self, part):
        """Where to find a part once this level is folded: its place at each level on the way."""
        if len(self.parts) == 1:
            return ()
        if part in self.own:
            return (self.own.index(part),)
        place = next(place for place, level in enumerate(self.inside) if part in level.parts)
        return len(self.own) + place, *self.inside[place].path_to(part)

    def fold(self, block):
        """Turn this level and the smaller ones into blocks. A single part stays as it is.

        Returns {level: what it is now}, the smallest first.
        """
        if len(self.parts) == 1:
            return {self: self.parts[0]}
        folded = {}
        for level in self.inside:
            folded |= level.fold(block)
        folded[self] = block.fold([*self.own, *(folded[level] for level in self.inside)])
        return folded
