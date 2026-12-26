"""Check what the README says about polymers and signals: `python -m research.wavelets.check` (under a minute)."""

from itertools import combinations

import numpy as np

from research.given import all_polymers
from research.wavelets.filters import can_be_undone, keep_energy, split_filters
from research.wavelets.haar import analyze, rebuild
from research.wavelets.modes import compose
from research.wavelets.pieces import table


def steps_until_rebuilt(levels, seed=0):
    """How many steps later the rebuilt signal is the same as the original."""
    signal = np.concatenate([np.random.default_rng(seed).normal(size=200), np.zeros(100)])
    again = rebuild(*analyze(signal, levels))
    return next(late for late in range(100) if np.allclose(again[late:], signal[: len(signal) - late]))


def filters(polymers):
    found = list(split_filters(polymers))
    pairs = [pair for pair in combinations(found, 2) if any(len(one) > 1 for one in pair)]
    return {
        "filters": len(found),
        "pairs that keep energy": sum(keep_energy(*pair) for pair in pairs),
        "pairs that can be undone": sum(can_be_undone(*pair) for pair in combinations(found, 2)),
    }


def compositions(polymers):
    results = [compose(polymer) for polymer in polymers if "switch" not in polymer.kinds]
    return {
        "polymers": len(results),
        "largest error": max(error for _, error in results),
        "most loops": max(len(loops) for loops, _ in results),
    }


if __name__ == "__main__":
    everyone = all_polymers()
    print("Haar from polymers, steps until rebuilt:", {levels: steps_until_rebuilt(levels) for levels in range(1, 6)})
    print(filters(everyone))
    print("taken apart and put together again:", compositions(everyone))
    print("pieces for 95%:", table())
