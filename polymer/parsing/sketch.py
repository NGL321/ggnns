"""A quick look at some parts, before working out whether they are a level."""

from collections import defaultdict
from functools import lru_cache

from ..recursion import Step
from .level import Level


class Sketch:
    """Some parts, some smaller levels, and the cables between them.

    own      parts that a level would add
    inside   the smaller levels
    look     what kinds of parts they are, and the kinds of cables between every two things.
             Equal levels have equal looks, but not the other way around
    """

    def __init__(self, own, inside, connections):
        self.own = own
        self.inside = inside
        self.owner = {part: part for part in own}
        for level in inside:
            self.owner |= dict.fromkeys(level.parts, level)
        self.crossing = [
            cable for cable in connections.among(self.owner) if self.owner[cable[1]] is not self.owner[cable[3]]
        ]
        kinds = defaultdict(set)
        for kind, source, _, target, _ in self.crossing:
            kinds[self.owner[source], self.owner[target]].add(kind)
        between = sorted(sorted(some) for some in kinds.values())
        smallest = inside[0].kind if inside else None
        self.look = sorted(connections.kinds[part] for part in own), len(inside), smallest and smallest[-1], between

    def finish(self, connections):
        """The level. Its kind is what this step looks like, and what the bottom looks like."""
        things = [*self.own, *self.inside]
        places = {thing: place for place, thing in enumerate(things)}
        joined = tuple(
            (kind, self._path(source, deeper, places), self._path(target, others, places))
            for kind, source, deeper, target, others in self.crossing
        )
        own_kinds = tuple(connections.kinds[part] for part in self.own)
        step, numbered = _make_step(own_kinds, len(self.inside), joined)
        parts = list(self.owner)
        return Level(
            parts=parts,
            kind=(step.pattern, self.inside[0].kind[-1] if self.inside else step.pattern),
            boundary=connections.boundary(parts),
            own=[things[place] for place in step.order],
            inside=[things[place] for place in step.holes],
            step=numbered,
            look=self.look,
        )

    def _path(self, part, deeper, places):
        owner = self.owner[part]
        return places[owner], *(owner.path_to(part) if isinstance(owner, Level) else ()), *deeper


@lru_cache(maxsize=10_000)
def _make_step(own_kinds, holes, joined):
    """Many groups look exactly the same, so steps are kept."""
    step = Step(dict(enumerate(own_kinds)), range(len(own_kinds), len(own_kinds) + holes), (0, False), joined)
    return step, step.numbered()
