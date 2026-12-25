"""Something with holes in it."""

from collections import Counter, defaultdict
from copy import copy
from dataclasses import replace
from itertools import islice

from .join import Join
from .orders import orders

TRIES = 200  # how many orders of look-alikes to compare


class Step:
    """What a level adds around the smaller levels inside it.

    In a recursive shape, every level is the same step, with smaller levels in the holes. What
    happens at the edge of a hole is described by ports: a port is all the places inside that are
    joined in the same way to the same thing.

    kinds         {part: what kind of part it is}, for the parts that the step adds
    holes         the parts that are cut out
    hole_kind     how a smaller level sits in its hole: how many copies, and whether they have
                  their own weights
    connections   [(kind, path of one end, path of the other)]; a path starts with a part

    order         the added parts, in an order that is the same for equal steps
    holes         the holes, in such an order as well
    joins         [Join]
    ports         {name: (the hole, the paths inside it)}
    pattern       equal for equal steps
    """

    def __init__(self, kinds, holes, hole_kind, connections):
        self.hole_kind = hole_kind
        best = None
        looks = kinds | dict.fromkeys(holes, "")
        for order in islice(orders([*kinds, *holes], looks), TRIES):
            own, cut = [part for part in order if part in kinds], [part for part in order if part not in kinds]
            groups = _group(own, cut, connections)
            if best is None or sorted(groups) < best:
                best, self.order, self.holes = sorted(groups), own, cut
                self.joins, self.ports = _name_ports(groups, cut)
        self.pattern = str((hole_kind, len(holes), [kinds[part] for part in self.order], best))

    def split(self, paths):
        """Sort paths that go into this level: the ones that end at its own parts, and the ones that go into a hole.

        Returns {(place in the order, the rest of the path)} and {hole number: the rest of the paths}.
        """
        own, deeper = set(), defaultdict(set)
        for part, *rest in paths:
            if part in self.order:
                own.add((self.order.index(part), tuple(rest)))
            else:
                deeper[self.holes.index(part)].add(tuple(rest))
        return own, dict(deeper)

    def numbered(self):
        """The same step, with places instead of parts: first the order, then the holes."""
        places = {part: place for place, part in enumerate([*self.order, *self.holes])}

        def number(end):
            return end if end in self.ports else (places[end[0]], *end[1:])

        step = copy(self)
        step.order, step.holes = [places[part] for part in self.order], [places[part] for part in self.holes]
        step.joins = [replace(join, source=number(join.source), target=number(join.target)) for join in self.joins]
        step.ports = {name: (places[hole], paths) for name, (hole, paths) in self.ports.items()}
        return step


def _group(order, holes, connections):
    """{(kind, one end, the other end): [(place in the list, path, other path)]}.

    An end is a part of the step or a whole hole. If two holes aren't joined completely, from
    every path to every other, their connections are kept apart. So are equal connections between
    the same two paths.
    """
    groups, seen = defaultdict(list), Counter()
    for place, (kind, source, target) in enumerate(connections):
        seen[kind, source, target] += 1
        if (number := seen[kind, source, target]) > 1:
            kind = f"{kind} #{number}"
        ends = [
            ("hole", holes.index(part)) if part in holes else ("own", order.index(part), tuple(inside))
            for part, *inside in (source, target)
        ]
        groups[(kind, *map(str, ends))].append((place, source, target))
    complete = {}
    for key, some in groups.items():
        sources, targets = ({connection[end] for connection in some} for end in (1, 2))
        if len(some) == len(sources) * len(targets):
            complete[key] = some
        else:
            complete |= {(*key[:1], f"{key[1]} {one[1][1:]}", f"{key[2]} {one[2][1:]}"): [one] for one in some}
    return complete


def _name_ports(groups, holes):
    joins, ports = [], {}
    for (kind, *names), some in groups.items():
        ends = []
        for side, path in enumerate(some[0][1:], start=1):
            if path[0] in holes:
                name = str((side, kind, *names))
                ports[name] = path[0], {connection[side][1:] for connection in some}
                ends.append(name)
            else:
                ends.append(path)
        joins.append(Join(kind, *ends, some[0][0]))
    return joins, ports
