"""Put things in order when some of them look the same."""

from itertools import groupby, permutations


def orders(things, looks):
    """Every order that sorts things by their looks. They differ only in how look-alikes are placed."""
    ranked = sorted(things, key=looks.get)
    return _join([list(group) for _, group in groupby(ranked, key=looks.get)])


def _join(groups):
    if not groups:
        yield []
        return
    first, *others = groups
    for one in permutations(first):
        for rest in _join(others):
            yield [*one, *rest]
