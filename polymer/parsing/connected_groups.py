"""Things that hang together."""

MOST = 20_000  # with more groups than this, the wiring is too dense to search


def connected_groups(things, beside, size):
    """Every group of this many things in which everything is joined, directly or through others in the group.

    beside   {thing: the things it is joined with}

    If there are too many, this returns none at all.
    """
    groups = {frozenset([thing]) for thing in things}
    for _ in range(size - 1):
        larger = set()
        for group in groups:
            for thing in group:
                larger.update(group | {other} for other in beside[thing] - group)
            if len(larger) > MOST:
                return []
        groups = larger
    places = {thing: place for place, thing in enumerate(things)}
    in_order = [sorted(group, key=places.get) for group in groups]
    return sorted(in_order, key=lambda group: [places[thing] for thing in group])
