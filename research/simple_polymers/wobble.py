"""Which memories survive weights that are a little off? `python wobble.py`"""

import numpy as np
from behaviors import find_behaviors
from list_polymers import list_polymers
from run import Bench

OFF_BY = 0.05  # every weight is off by up to 5%
TRIES = 200
WAIT = 100


def main():
    polymers = [polymer for size in (1, 2) for polymer in list_polymers(size)]
    behaviors = find_behaviors(polymers)
    remembers = {
        "level": ("a tap", _holds_a_tap),
        "echo": ("a tap", _holds_a_tap),
        "chooses": ("which signal came first", _holds_a_choice),
    }
    for behavior, (what, test) in remembers.items():
        some = [polymer for polymer, found in zip(polymers, behaviors) if behavior in found]
        kept = np.mean([test(_wobble(Bench(some), seed)) for seed in range(TRIES)], axis=0)
        print(f"\nstill holds {what} after {WAIT} steps, {len(some)} polymers: {kept.mean():.0%}")
        for share, polymer in sorted(zip(kept, some), key=lambda pair: -pair[0])[:6]:
            print(f"  {share:4.0%}  {polymer}")


def _wobble(bench, seed):
    bench.matrices *= 1 + np.random.default_rng(seed).uniform(-OFF_BY, OFF_BY, bench.matrices.shape)
    return bench


def _holds_a_tap(bench):
    """What the tap left behind is still between half and one and a half times what it was."""
    off, tap = np.zeros(WAIT + 8), np.zeros(WAIT + 8)
    tap[0] = 1
    kept = []
    for a, b in ((tap, off), (off, tap)):
        left = np.abs(bench.run(a, b) - bench.run(off, off))
        before, after = left[:, 4:8].max(axis=1), left[:, -4:].max(axis=1)
        kept.append((before > 0.1) & (after > 0.5 * before) & (after < 1.5 * before))
    return np.any(kept, axis=0)


def _holds_a_choice(bench):
    early, later = np.ones(WAIT + 8), np.ones(WAIT + 8)
    later[:8] = 0
    difference = np.abs(bench.run(early, later) - bench.run(later, early))[:, -4:]
    return difference.min(axis=1) > 0.5


if __name__ == "__main__":
    main()
