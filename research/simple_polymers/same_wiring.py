"""Tell whether two polymers are the same drawing."""

from itertools import permutations

from joined import OUTSIDE

SWAPPED = {"A": "B", "B": "A", "on": "on"}


def wiring_key(polymer):
    """Equal for polymers that differ only in the order of their monomers, or in which signal is called A."""
    others = range(1, len(polymer.kinds))
    return min(_write(polymer, (0, *order), swap) for order in permutations(others) for swap in (False, True))


def _write(polymer, order, swap):
    places = {number: place for place, number in enumerate(order)}

    def name(source):
        if source in OUTSIDE:
            return SWAPPED[source] if swap else source
        return str((places[source[0]], source[1]))

    written = []
    for number in order:
        heard = [(name(source), sign) for source, sign in zip(polymer.sources[number], polymer.signs[number])]
        written.append((polymer.kinds[number], sorted(heard) if polymer.kinds[number] == "mixer" else heard))
    return str(written)
