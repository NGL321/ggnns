"""Which polymers stay in their family when their weights are off? The tests are those of the atlas."""

from dataclasses import dataclass

import numpy as np

from research.given import all_polymers  # noqa: F401  (puts the first experiments within reach)
from research.weights.weighted import HALFWAY, RIGHT_ABOVE_0, drawn, weighted

from behaviors import find_behaviors  # isort: skip
from families import family  # isort: skip


@dataclass(frozen=True)
class Condition:
    """spread    off by up to this share, or for 3: anything between 1/3 and 3
    built_in  keepers and turners are exact
    closes    above which value a control closes its switch
    """

    spread: float
    built_in: bool = True
    closes: float = HALFWAY


CONDITIONS = {
    "1%": Condition(0.01),
    "5%": Condition(0.05),
    "20%": Condition(0.2),
    "1/3 to 3": Condition(3),
    "5%, keepers and turners too": Condition(0.05, built_in=False),
    "5%, any control above 0 closes": Condition(0.05, closes=RIGHT_ABOVE_0),
}


def families_of(bench):
    return np.array([family(found) for found in find_behaviors(range(len(bench)), bench=bench)])


def families_when_drawn(polymers, condition, draws, seed=0):
    """[draw, polymer]: the family that each one lands in."""
    bench, random = weighted(polymers, condition.closes), np.random.default_rng(seed)
    return np.array([families_of(drawn(bench, condition.spread, random, condition.built_in)) for _ in range(draws)])
