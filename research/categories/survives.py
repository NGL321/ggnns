"""What is kept when polymers are joined? Every property against every way of joining."""

from dataclasses import dataclass, field

import numpy as np

from research.categories.joining import added, hears, in_a_row, neurons, with_a_loop
from research.categories.properties import PROPERTIES, properties
from research.given import short_name
from research.packed import NEURONS

FEEDING, ADDING, LOOPING = JOINS = "one feeds the other", "both are added", "one hears itself"
MAKE = {FEEDING: in_a_row, ADDING: added, LOOPING: with_a_loop}
SAMPLE = 12000


@dataclass
class Kept:
    """had       ways of joining in which every part has the property
    lost      in how many of them the whole doesn't
    examples  the simplest of those, as names of the parts
    returns   ways in which some part doesn't have it, but the whole does
    """

    had: int = 0
    lost: int = 0
    returns: int = 0
    examples: list = field(default_factory=list)


def ways(polymers, join, sample=SAMPLE, seed=0):
    """Places of the parts for each way of joining. With at most three monomers in the whole, it's all of them. Larger ones
    are a sample."""
    random = np.random.default_rng(seed)
    if join == LOOPING:
        return [(place,) for place, polymer in enumerate(polymers) if hears(polymer, "B")]
    small = [place for place, polymer in enumerate(polymers) if len(polymer.kinds) <= 2]
    extra = int(join == ADDING)
    pairs = [
        (one, other)
        for one in small
        for other in small
        if (join == FEEDING or one <= other) and neurons(polymers[one]) + neurons(polymers[other]) + extra <= NEURONS
    ]
    size = [len(polymers[one].kinds) + len(polymers[other].kinds) + extra for one, other in pairs]
    all_small = [pair for pair, monomers in zip(pairs, size) if monomers <= 3]
    larger = [pair for pair, monomers in zip(pairs, size) if monomers > 3]
    chosen = random.choice(len(larger), min(sample, len(larger)), replace=False) if larger else []
    return all_small + [larger[place] for place in chosen]


def kept(polymers, join, holds, sample=SAMPLE):
    """{property: Kept}. `holds` has the properties of the polymers themselves."""
    parts = ways(polymers, join, sample)
    whole = properties([MAKE[join](*(polymers[place] for place in some)) for some in parts])
    names = [short_name(polymer) for polymer in polymers]
    result = {}
    for name in PROPERTIES:
        had = np.array([all(holds[name][place] for place in some) for some in parts])
        lost = np.flatnonzero(had & ~whole[name])
        simplest = sorted(lost, key=lambda way: _simple([names[place] for place in parts[way]]))[:5]
        result[name] = Kept(
            had=int(had.sum()),
            lost=len(lost),
            returns=int((~had & whole[name]).sum()),
            examples=[tuple(names[place] for place in parts[way]) for way in simplest],
        )
    return result


def _simple(names):
    return sum(name.count("(") for name in names), sum(map(len, names)), names
