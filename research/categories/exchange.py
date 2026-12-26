"""Swap a part for another one that means the same. Does the whole stay the same?"""

import numpy as np

from research.categories.joining import added, in_a_row, neurons
from research.categories.meaning import alike, any_numbers, meanings
from research.packed import NEURONS

RUNS, STEPS = 300, 44
PLACES = {
    "it feeds the other": in_a_row,
    "the other feeds it": lambda part, other: in_a_row(other, part),
    "both are added": added,
}


def exchanged(polymers, labels, signals, tries=12, seed=1):
    """(how many swaps were tried, those that changed the whole). A swap is (part, other part with the same label, where,
    what it was joined with), as places in `polymers`."""
    random = np.random.default_rng(seed)
    fits = [place for place, polymer in enumerate(polymers) if neurons(polymer) <= NEURONS // 2]
    tried, changed = 0, []
    for group in alike(labels):
        for part, other in ((group[0], one) for one in group[1:]):
            for where, make in PLACES.items():
                with_it = [
                    place
                    for place in random.choice(fits, tries)
                    if max(neurons(polymers[part]), neurons(polymers[other])) + neurons(polymers[place]) < NEURONS
                ]
                if not with_it:
                    continue
                before = meanings([make(polymers[part], polymers[place]) for place in with_it], signals)
                after = meanings([make(polymers[other], polymers[place]) for place in with_it], signals)
                tried += len(with_it)
                changed += [
                    (part, other, where, place) for place, one, two in zip(with_it, before, after) if one != two
                ]
    return tried, changed


def some_signals(kind=any_numbers, seed=9):
    return kind(np.random.default_rng(seed), RUNS, STEPS)
