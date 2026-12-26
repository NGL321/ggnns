"""How well each wiring guesses what's hidden behind noise: `python -m research.control.write_guess`.

Writes tables/guess.csv with the best wirings for each kind of hidden thing. This takes about ten minutes on two cores.
"""

import time
from pathlib import Path

import numpy as np

from research.control.csv_table import write
from research.control.noise import NOISY, best_guess_tested, improve, learn, test
from research.control.strengths import strengths
from research.control.wirings import wirings
from research.given import short_name

TABLE = Path(__file__).parent / "tables" / "guess.csv"
BEST = 60  # of each number of monomers
OFF, TRIES = 0.05, 5


def when_off(bench, noisy, seed=3):
    """The mean squared error if every weight is off by up to 5%: the median of a few tries."""
    random = np.random.default_rng(seed)
    tries = []
    for _ in range(TRIES):
        factor = np.where(bench.wires, random.uniform(1 - OFF, 1 + OFF, bench.weights.shape), 1)
        tries.append(test(bench.with_weights(bench.weights * factor), noisy))
    return np.median(tries, axis=0)


def best_of_each_size(errors, monomers):
    """The places of the best ones with one, two and three monomers."""
    sizes = [np.flatnonzero(monomers == count) for count in (1, 2, 3)]
    return np.concatenate([some[np.argsort(errors[some])][:BEST] for some in sizes])


def rows(polymers, say=print):
    monomers, start = np.array([len(polymer.kinds) for polymer in polymers]), time.time()
    result = []
    for noisy in NOISY:
        found = learn(polymers, noisy)
        chosen = best_of_each_size(test(found, noisy), monomers)
        bench = improve(found.some(chosen), noisy)
        least, errors, sloppy = best_guess_tested(noisy), test(bench, noisy), when_off(bench, noisy)
        for place in np.lexsort((errors, monomers[chosen])):
            polymer = polymers[chosen[place]]
            result.append(
                {
                    "wiring": short_name(polymer),
                    "monomers": len(polymer.kinds),
                    "hidden": noisy.world.name,
                    "smallest possible error": f"{least:.4g}",
                    "error": f"{errors[place]:.4g}",
                    "error over the smallest": f"{errors[place] / least:.4g}",
                    "the same with weights off by 5%": f"{sloppy[place] / least:.4g}",
                    "weights": " ".join(f"{weight:.4g}" for weight in strengths(polymer, bench, place)),
                }
            )
        say(f"{noisy.world.name}: {time.time() - start:.0f} s")
    return result


if __name__ == "__main__":
    write(TABLE, rows(wirings(), lambda text: print(text, flush=True)))
