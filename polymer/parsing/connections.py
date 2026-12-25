"""How the parts of a block are joined."""

from collections import defaultdict

from ..rules import rule_key
from .find_boundary import find_boundary
from .find_home import find_home
from .row import Row
from .strip_copies import strip_copies


class Connections:
    """The cables between the parts of one block, looked up by part.

    kinds    {part: what it looks like, with its size and the cables from itself to itself}
    beside   {part: the parts it is joined with}
    tries    how many groups may still be looked at, so that a tangle of wires doesn't take forever
    """

    def __init__(self, block, cables):
        self.cables = cables
        self.tries = 50_000
        self.places = {part: place for place, part in enumerate(block.parts)}
        self.from_part = defaultdict(list)
        self.beside = defaultdict(set)
        loops = defaultdict(list)
        for cable in cables:
            if find_home(cable) is not block:
                continue
            (source, *deeper), (target, *others) = block.path_to(cable.source), block.path_to(cable.target)
            axes, _ = strip_copies(cable.axes, block.copies_around())
            rules = [(axis.senders, axis.listeners, rule_key(axis.rule, exact=True)) for axis in axes]
            kind = str((rules, cable.next, cable.describe_fixed()))
            if source is target:
                loops[source].append((kind, _places(source, deeper), _places(target, others)))
                continue
            self.from_part[source].append((kind, _places(source, deeper), target, _places(target, others)))
            self.beside[source].add(target)
            self.beside[target].add(source)
        self.kinds = {}
        for part in block.parts:
            look = (part.neurons, len(part.members)) if isinstance(part, Row) else id(part)
            self.kinds[part] = str((look, sorted(loops[part])))

    def among(self, parts):
        """[(kind, source, path in the source, target, path in the target)] for all cables between these parts."""
        return [
            (kind, source, path, target, other)
            for source in parts
            for kind, path, target, other in self.from_part[source]
            if target in parts
        ]

    def are_joined(self, some, others):
        return any(not self.beside[part].isdisjoint(others) for part in some)

    def beside_all(self, parts, kinds=None):
        """Everything that is joined with any of these parts, if it is of the right kind."""
        found = {other for part in parts for other in self.beside[part]}
        return {part for part in found if kinds is None or self.kinds[part] in kinds}.difference(parts)

    def in_order(self, parts):
        return sorted(parts, key=self.places.get)

    def boundary(self, parts):
        return find_boundary(parts, self.cables)


def _places(part, path):
    return tuple(outer.parts.index(inner) for outer, inner in zip([part, *path], path))
