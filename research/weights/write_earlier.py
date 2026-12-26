"""The main statements of the earlier explorations with random weights: `python -m research.weights.write_earlier`.

Writes tables/earlier.csv: each number is a share. This takes about four minutes on two cores.
"""

import csv
from pathlib import Path

import numpy as np

from research.given import all_polymers, named
from research.weights.dials import count_dials
from research.weights.earlier import (
    agree,
    holes,
    is_a_latch,
    leftover,
    pump,
    remembers,
    still_rounds_to_the_same,
    told_by_eigenvalues,
)
from research.weights.kept import families_of
from research.weights.lasting import lasting
from research.weights.weighted import drawn, weighted

TABLE = Path(__file__).parent / "tables" / "earlier.csv"
SPREADS = {"exact": None, "1%": 0.01, "5%": 0.05, "20%": 0.2, "1/3 to 3": 3}
DRAWS = 6
SHUFFLES = "turner(switch(switch(A, 2nd of ↩turner), 2nd of ↩turner))"
GROWS = 1e-6


def measures(polymers):
    """name: a function of (polymers with weights, spread, random) that gives a share."""
    exact = weighted(polymers)
    switch = np.array(["switch" in polymer.kinds for polymer in polymers])
    straight, gated = np.flatnonzero(~switch), np.flatnonzero(switch)
    detectors = np.flatnonzero(families_of(exact) == "Change detectors")
    held_inside = np.array(["keeper" in polymer.kinds or "turner" in polymer.kinds for polymer in polymers])
    latch = is_a_latch(exact) & ~held_inside
    shuffles = exact.some([polymers.index(named(SHUFFLES, polymers))] * 25)

    def with_weights(places, spread, random):
        return exact.some(places) if spread is None else drawn(exact.some(places), spread, random)

    def eigenvalues(spread, random):
        some = with_weights(straight, spread, random)
        return agree(told_by_eigenvalues(some), lasting(some))

    def pumps(spread, random):
        some = with_weights(gated[random.random(len(gated)) < 1 / DRAWS], spread, random)
        single, any_order = pump(some)
        calm = single <= 1 + GROWS
        return (any_order[calm] > 1 + GROWS).mean()

    return {
        "eigenvalues tell what a tap leaves": eigenvalues,
        "calm frames in some order grow": pumps,
        "remembers for good, without a switch": lambda spread, random: remembers(
            with_weights(straight, spread, random), random
        ).mean(),
        "remembers for good, with a switch": lambda spread, random: remembers(
            with_weights(gated, spread, random), random
        ).mean(),
        "still a latch, loops alone": lambda spread, random: is_a_latch(
            with_weights(latch & ~switch, spread, random)
        ).mean(),
        "still a latch, loops with switches": lambda spread, random: is_a_latch(
            with_weights(latch & switch, spread, random)
        ).mean(),
        "small readouts round to the same": lambda spread, random: _share(
            *still_rounds_to_the_same(exact, spread or 1e-12, random)
        ),
        "the shuffle of five rounds to the same": lambda spread, random: still_rounds_to_the_same(
            shuffles, spread or 1e-12, random, most=np.inf
        )[1].mean(),
        "change detectors leave more than 1%": lambda spread, random: (
            leftover(exact, detectors, spread or 1e-12, random) > 0.01
        ).mean(),
    }


def _share(of, true):
    return true[of].mean()


def rows(polymers, draws=DRAWS):
    bench = weighted(polymers)
    pairs = [(one, other) for one, other in zip(holes(bench), count_dials(bench)) if one is not None]
    result = [
        {"statement": "holes = dials, where signals reach every part"}
        | dict.fromkeys(SPREADS, f"{np.mean([one == other for one, other in pairs]):.4f}")
    ]
    for name, share in measures(polymers).items():
        random = np.random.default_rng(0)
        found = {
            spread: np.mean([share(value, random) for _ in range(draws if value else 1)])
            for spread, value in SPREADS.items()
        }
        result.append({"statement": name} | {spread: f"{value:.4f}" for spread, value in found.items()})
    return result


if __name__ == "__main__":
    written = rows(all_polymers())
    with TABLE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, written[0].keys())
        writer.writeheader()
        writer.writerows(written)
