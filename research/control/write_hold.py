"""Which wirings hold which world against which push: `python -m research.control.write_hold`.

Writes tables/hold.csv with a line for each wiring that can. This takes about ten minutes on two cores.
"""

import time
from pathlib import Path

import numpy as np

from research.control.csv_table import write
from research.control.hold import exact_when_off, find, judge, left_when_leaky
from research.control.larger import NOW_BEFORE_AND_SUM
from research.control.model import goes_on
from research.control.strengths import strengths
from research.control.wirings import wirings
from research.control.worlds import NONE, PUSHES, STEADY, SWING_4, WORLDS
from research.given import short_name

TABLE = Path(__file__).parent / "tables" / "hold.csv"
NEAR = 0.05  # this close to 0 at the ends counts as held
MOST = 0.5  # of all tries with weights that are off: then it's the wiring that does it
LEAK = 0.01


def tasks():
    """The world that obeys meets every kind of push, and the others the three that matter most."""
    return [(world, push) for world in WORLDS for push in (PUSHES if world is WORLDS[0] else (NONE, STEADY, SWING_4))]


def rows(polymers, say=print):
    names, start = [short_name(polymer) for polymer in polymers], time.time()
    result = []
    for world, push in tasks():
        found = find(polymers, world, push)
        steady = exact_when_off(found.bench, world, push)
        worst = judge(found.bench, world, push)[1]
        held = np.flatnonzero((steady >= MOST) | (worst < NEAR))
        some = found.bench.some(held)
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
                    "off on average": f"{found.distance[place]:.3g}",
                    "share of random weights": f"{found.share[place]:.3g}",
                    "weights": " ".join(f"{weight:.4g}" for weight in strengths(polymers[place], found.bench, place)),
                }
            )
        say(
            f"{world.name}, {push}: {(steady >= MOST).sum()} by wiring, {len(held)} in all, {time.time() - start:.0f} s"
        )
    return result


if __name__ == "__main__":
    write(TABLE, rows([*wirings(), NOW_BEFORE_AND_SUM], lambda text: print(text, flush=True)))
