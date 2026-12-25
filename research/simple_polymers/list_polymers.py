"""Every way to join a number of monomers."""

from itertools import combinations, permutations, product

from joined import INPUTS, OUTPUTS, OUTSIDE, Polymer
from same_wiring import wiring_key


def list_polymers(size):
    """Every polymer of this many monomers in which all of them matter to the first one, each wiring once.

    Two inputs of one monomer never hear the same thing. At least one signal comes in.
    """
    seen = set()
    for kinds in product(INPUTS, repeat=size):
        if list(kinds[1:]) != sorted(kinds[1:]):
            continue  # the same monomers in another order
        outputs = [(number, port) for number, kind in enumerate(kinds) for port in range(OUTPUTS[kind])]
        for choice in product(*(list(_inputs(number, kind, outputs)) for number, kind in enumerate(kinds))):
            polymer = Polymer(kinds, *zip(*choice))
            if _is_whole(polymer) and (key := wiring_key(polymer)) not in seen:
                seen.add(key)
                yield polymer


def _inputs(number, kind, outputs):
    """Every (sources, signs) for one monomer. Only relays and mixers come with a minus."""
    heard = [*OUTSIDE, *(output for output in outputs if output[0] != number)]
    if kind == "mixer":
        yield from product(combinations(heard, 2), [(1, 1), (1, -1), (-1, 1)])
    elif kind == "switch":
        yield from product(permutations(heard, 2), [(1, 1)])
    else:
        yield from product(((source,) for source in heard), [(1,), (-1,)] if kind == "relay" else [(1,)])


def _is_whole(polymer):
    reached, waiting = {0}, [0]
    outside = set()
    while waiting:
        for source in polymer.sources[waiting.pop()]:
            if source in OUTSIDE:
                outside.add(source)
            elif source[0] not in reached:
                reached.add(source[0])
                waiting.append(source[0])
    return len(reached) == len(polymer.kinds) and "A" in outside
