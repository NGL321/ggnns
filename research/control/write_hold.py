"""Which wirings hold which world against which push: `python -m research.control.write_hold`.

Writes tables/hold.csv with a line for each wiring that can. It needs tables/exact.csv, and takes about 20 minutes on two cores.
"""

import time
from pathlib import Path

import numpy as np

from research.control.csv_table import read, write
from research.control.hold import exact_when_off, find, judge, left_when_leaky
from research.control.model import goes_on
from research.control.strengths import strengths, with_strengths
from research.control.wirings import wirings
from research.control.worlds import NONE, PUSHES, STEADY, SWING_4, WORLDS
from research.given import short_name

TABLES = Path(__file__).parent / "tables"
NEAR = 0.05  # this close to 0 at the ends counts as held
MOST = 0.5  # of all tries with weights that are off: then it's the wiring that does it
LEAK = 0.01


def tasks():
    """The world that obeys meets every kind of push, and the others the three that matter most."""
    return [(world, push) for world in WORLDS for push in (PUSHES if world is WORLDS[0] else (NONE, STEADY, SWING_4))]


def calmest_known(polymers, world):
    """The polymers with the weights from tables/exact.csv. There are none for those with a switch, so theirs stay 1."""
    known = {row["wiring"]: row["weights"] for row in read(TABLES / "exact.csv") if row["world"] == world.name}
    return with_strengths(
        polymers,
        [
            [float(one) for one in known[name].split()]
            if (name := short_name(polymer)) in known
            else [1.0] * len(polymer.wires)
            for polymer in polymers
        ],
    )


def best_known(polymers, world, push):
    """(polymers with the best weights, how often it's exact with weights that are off, share of random weights that do it).

    The search looks for weights that keep the world close on average. A wiring that cancels the push slowly can lose against its
    own quick guess that way. Then the weights that let everything die out fastest are the better ones."""
    calm = calmest_known(polymers, world)
    found = find(calm, world, push)
    steady, steady_calm = exact_when_off(found.bench, world, push), exact_when_off(calm, world, push)
    weights = np.where((steady_calm > steady)[:, None, None], calm.weights, found.bench.weights)
    return calm.with_weights(weights), np.maximum(steady, steady_calm), found.share


def rows(polymers, say=print):
    names, start = [short_name(polymer) for polymer in polymers], time.time()
    result = []
    for world, push in tasks():
        bench, steady, share = best_known(polymers, world, push)
        distance, worst = judge(bench, world, push)
        held = np.flatnonzero((steady >= MOST) | (worst < NEAR))
        some = bench.some(held)
        inside, left = goes_on(some, world, push), left_when_leaky(some, world, push, LEAK)
        for place, knows, leaks in zip(held, inside, left):
            result.append(
                {
                    "wiring": names[place],
                    "monomers": len(polymers[place].kinds),
                    "world": world.name,
                    "push": push,
                    "by wiring": int(steady[place] >= MOST),
                    "exact when weights are off": f"{steady[place]:.2g}",
                    "left at the end": f"{worst[place]:.2g}",
                    "left if keepers and turners leak": f"{leaks:.2g}",
                    "goes on when cut off": f"{knows:.2g}",
                    "off on average": f"{distance[place]:.3g}",
                    "share of random weights": f"{share[place]:.3g}",
                    "weights": " ".join(f"{weight:.4g}" for weight in strengths(polymers[place], bench, place)),
                }
            )
        say(
            f"{world.name}, {push}: {(steady >= MOST).sum()} by wiring, {len(held)} in all, {time.time() - start:.0f} s"
        )
    return result


if __name__ == "__main__":
    write(TABLES / "hold.csv", rows(wirings(), lambda text: print(text, flush=True)))
