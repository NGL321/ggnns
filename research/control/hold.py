"""Which wirings bring a world to rest, with some weights?"""

from ctypes import c_double
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from research.compiled import compiled, pointer
from research.control.worlds import episode

FAST = Path(__file__).parent / "fast"
DRAWS, ROUNDS = 1500, 400
SEGMENTS, STEPS = 4, 200
CLOSE = 0.01
EXACT = 1e-6
OFF, TRIES = 0.05, 10  # for the test whether the exact weights matter


@dataclass
class Held:
    """Everything is per wiring.

    bench     the wirings with the best weights that were found
    distance  how far the world is off on average
    worst     the largest distance at the ends of the segments
    share     which share of random weights ends up close to 0
    """

    bench: object
    distance: np.ndarray
    worst: np.ndarray
    share: np.ndarray


def find(bench, world, push, seed=0):
    """Tries many random weights, and those that the polymers have. Then it improves the best of them."""
    count, signals = len(bench), _signals(push, SEGMENTS, STEPS, seed)
    best = np.zeros_like(bench.weights)
    distance, worst, share = np.zeros(count), np.zeros(count), np.zeros(count)
    wires, numbers = np.ascontiguousarray(bench.wires, np.int32), world.packed()
    compiled(FAST / "hold.c").find_all(
        *bench.packed(), pointer(wires), pointer(numbers), DRAWS, ROUNDS, 2 * STEPS, SEGMENTS * STEPS, STEPS,
        *map(pointer, signals), c_double(CLOSE), *map(pointer, (best, distance, worst, share)),
    )  # fmt: skip
    return Held(bench.with_weights(best), distance, worst, share)


def judge(bench, world, push, segments=3, steps=3000, seed=1):
    """(how far off on average, the largest distance at the ends) with the weights that they have, over a long time."""
    distance, worst = np.zeros(len(bench)), np.zeros(len(bench))
    signals, numbers = _signals(push, segments, steps, seed), world.packed()
    compiled(FAST / "hold.c").judge_all(
        *bench.packed(),
        pointer(numbers),
        segments * steps,
        steps,
        *map(pointer, signals),
        pointer(distance),
        pointer(worst),
    )
    return distance, worst


def exact_when_off(bench, world, push, seed=2):
    """How often the world still comes to rest at exactly 0 when every weight is off by up to 5%. Keepers and turners stay
    exact inside. If it's often, the exact weights don't matter, so it's the wiring that does it."""
    random = np.random.default_rng(seed)
    count = np.zeros(len(bench))
    for _ in range(TRIES):
        factor = np.where(bench.wires, random.uniform(1 - OFF, 1 + OFF, bench.weights.shape), 1)
        count += judge(bench.with_weights(bench.weights * factor), world, push)[1] < EXACT
    return count / TRIES


def film(bench, world, pushes, kicks, cut=None):
    """([polymer, step] readings, the same for pushes). From the step `cut` on, it no longer hears the world."""
    steps = len(pushes)
    readings, said = np.zeros((len(bench), steps)), np.zeros((len(bench), steps))
    signals, numbers = [np.ascontiguousarray(one, float) for one in (pushes, kicks)], world.packed()
    compiled(FAST / "hold.c").film_all(
        *bench.packed(),
        pointer(numbers),
        steps,
        steps if cut is None else cut,
        *map(pointer, signals),
        pointer(readings),
        pointer(said),
    )
    return readings, said


def _signals(push, segments, steps, seed):
    return [np.ascontiguousarray(one, float) for one in episode(push, segments, steps, np.random.default_rng(seed))]


def left_when_leaky(bench, world, push, leak, seed=4):
    """The largest distance at the ends if every keeper and turner loses a share of what it holds in each step."""
    leaky = np.where(bench.inside, bench.weights * (1 - leak), bench.weights)
    return judge(bench.with_weights(leaky), world, push, seed=seed)[1]
