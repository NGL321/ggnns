"""Three ways to build something larger: one polymer feeds another, two are added, or one hears itself."""

from research.given import OUTPUTS, OUTSIDE, Polymer


def in_a_row(first, second):
    """`second` hears what `first` says wherever it would hear A. If both hear B, it's the same B."""
    place = len(second.kinds)
    heard = tuple(tuple((place, 0) if source == "A" else source for source in sources) for sources in second.sources)
    return Polymer(second.kinds + first.kinds, heard + _moved(first, place), second.signs + first.signs)


def added(one, other):
    """A mixer that hears both. They hear the same A and the same B."""
    after = 1 + len(one.kinds)
    return Polymer(
        ("mixer", *one.kinds, *other.kinds),
        (((1, 0), (after, 0)), *_moved(one, 1), *_moved(other, after)),
        ((1, 1), *one.signs, *other.signs),
    )


def with_a_loop(polymer):
    """It hears what it said itself wherever it would hear B."""
    heard = tuple(tuple((0, 0) if source == "B" else source for source in sources) for sources in polymer.sources)
    return Polymer(polymer.kinds, heard, polymer.signs)


def neurons(polymer):
    return sum(OUTPUTS[kind] for kind in polymer.kinds)


def hears(polymer, signal):
    return any(signal in sources for sources in polymer.sources)


def _moved(polymer, places):
    return tuple(
        tuple(source if source in OUTSIDE else (source[0] + places, source[1]) for source in sources)
        for sources in polymer.sources
    )
