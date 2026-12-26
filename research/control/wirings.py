"""All wirings of up to three monomers for a controller. A is what it reads: how far the world is from where it should be."""

from itertools import permutations

from research.given import OUTSIDE, Polymer, all_polymers


def wirings():
    """Every wiring that hears A but not B, once. Signs are left out, because the weights are free anyway."""
    found = {}
    for polymer in all_polymers():
        if not hears(polymer, "B"):
            plain = Polymer(polymer.kinds, polymer.sources, tuple((1,) * len(signs) for signs in polymer.signs))
            found.setdefault(_key(plain), plain)
    return list(found.values())


def hears(polymer, signal):
    return any(signal in sources for sources in polymer.sources)


def _key(polymer):
    """Equal for wirings that differ only in the order of their monomers."""
    return min(_written(polymer, (0, *order)) for order in permutations(range(1, len(polymer.kinds))))


def _written(polymer, order):
    places = {number: place for place, number in enumerate(order)}
    lines = []
    for number in order:
        heard = [
            source if source in OUTSIDE else f"{places[source[0]]}.{source[1]}" for source in polymer.sources[number]
        ]
        lines.append((polymer.kinds[number], sorted(heard) if polymer.kinds[number] == "mixer" else heard))
    return str(lines)


def has_copies(polymer):
    """Whether two of its monomers are of the same kind and hear the same. Then they always say the same, too."""
    seen = [
        (kind, tuple(sorted(map(str, sources))) if kind == "mixer" else sources)
        for kind, sources in zip(polymer.kinds, polymer.sources)
    ]
    return len(set(seen)) < len(seen)
