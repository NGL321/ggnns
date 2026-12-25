"""How the monomers of a polymer are joined."""

from joined import OUTSIDE


def shape(polymer):
    """loop: some monomer hears itself through others. two routes: a signal arrives by more than one way.

    Everything else is a line.
    """
    joined = [(source[0], listener) for source, listener, _ in polymer.wires if source not in OUTSIDE]
    if _has_loop(joined, len(polymer.kinds)):
        return "loop"
    starts = [*OUTSIDE[:2], *range(1, len(polymer.kinds))]
    return "two routes" if any(_routes(polymer, start) > 1 for start in starts) else "line"


def _has_loop(joined, size):
    """Take away monomers that nobody hears, until none is left or all of the rest hear each other."""
    left = set(range(size))
    while left:
        unheard = {one for one in left if not any(source == one and other in left for source, other in joined)}
        if not unheard:
            return True
        left -= unheard
    return False


def _routes(polymer, start):
    """In how many ways a signal gets from a source or a monomer to the first monomer."""
    total = 0
    for source, listener, _ in polymer.wires:
        if (source if source in OUTSIDE else source[0]) == start:
            total += 1 if listener == 0 else _routes(polymer, listener)
    return total
