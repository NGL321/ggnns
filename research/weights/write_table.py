"""What every polymer does with weights of any strength: `python -m research.weights.write_table`.

Writes tables/polymers.csv. This takes about 20 minutes on two cores.
"""

import csv
import time
from pathlib import Path

import numpy as np

from research.given import all_polymers, short_name
from research.weights.dials import count_dials
from research.weights.kept import CONDITIONS, families_of
from research.weights.lasting import KEEPS, lasting
from research.weights.long_run import CHAOS, ENDS, RHYTHM, RUNS_AWAY, long_run
from research.weights.weighted import drawn, weighted

TABLE = Path(__file__).parent / "tables" / "polymers.csv"
DRAWS = 16  # of all weights, for each condition
LONG_DRAWS = 100  # for the long run, where rare things are looked for
WIDE = "1/3 to 3"


def rows(polymers, say=print):
    start = time.time()
    exact = weighted(polymers)
    family, left, ends = families_of(exact), lasting(exact), long_run(exact).ends
    result = [
        {
            "polymer": short_name(polymer),
            "monomers": len(polymer.kinds),
            "dials": dials,
            "family": family[place],
            "a tap": left[place],
            "held": " ".join(ENDS[end].replace(" ", "-") for end in ends[place]),
        }
        for place, (polymer, dials) in enumerate(zip(polymers, count_dials(exact).tolist()))
    ]
    for seed, (name, condition) in enumerate(CONDITIONS.items()):
        same, keeps = np.zeros(len(polymers)), np.zeros(len(polymers))
        bench, random = weighted(polymers, condition.closes), np.random.default_rng(seed)
        for _ in range(DRAWS):
            some = drawn(bench, condition.spread, random, condition.built_in)
            same += families_of(some) == family
            keeps += lasting(some) == KEEPS
        for row, one, other in zip(result, same / DRAWS, keeps / DRAWS):
            row |= {f"same family, {name}": f"{one:.3g}", f"keeps a tap, {name}": f"{other:.3g}"}
        say(f"{name}: {time.time() - start:.0f} s")
    random, seen = np.random.default_rng(100), np.zeros((len(polymers), len(ENDS)))
    lengths = [set() for _ in polymers]
    for _ in range(LONG_DRAWS):
        found = long_run(drawn(exact, CONDITIONS[WIDE].spread, random))
        for end in range(len(ENDS)):
            seen[:, end] += (found.ends == end).any(axis=1)
        for place in np.flatnonzero((found.ends == RHYTHM).any(axis=1)):
            lengths[place] |= set(found.lengths[place][found.ends[place] == RHYTHM].tolist())
    for row, share, some in zip(result, seen / LONG_DRAWS, lengths):
        row |= {
            "rhythm": f"{share[RHYTHM]:.3g}",
            "chaos": f"{share[CHAOS]:.3g}",
            "runs away": f"{share[RUNS_AWAY]:.3g}",
        }
        row["lengths of rhythms"] = " ".join(map(str, sorted(some)))
    say(f"the long run: {time.time() - start:.0f} s")
    return result


if __name__ == "__main__":
    TABLE.parent.mkdir(exist_ok=True)
    written = rows(all_polymers(), lambda text: print(text, flush=True))
    with TABLE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, written[0].keys())
        writer.writeheader()
        writer.writerows(written)
