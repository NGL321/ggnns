"""How well can a polymer guess what's hidden behind noise? And how well could anyone?"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from research.compiled import compiled, pointer
from research.control.worlds import World
from research.weights.weighted import weighted

FAST = Path(__file__).parent / "fast"
DRAWS, ROUNDS = 600, 500
FIRST, STEPS, LONG = 500, 3000, 40000
START = 60  # the first steps don't count
TEST = 100000


@dataclass(frozen=True)
class Noisy:
    """A world that's shaken by random numbers of this size in every step. The reading gets noise of size 1."""

    world: World
    shaken: tuple


EIGHTH = float(np.sqrt(0.5))
NOISY = (
    Noisy(World("wanders", "Every step adds something random.", ((1, 0), (0, 0))), (0.3, 0)),
    Noisy(World("drifts", "Its speed wanders.", ((1, 1), (0, 1))), (0, 0.05)),
    Noisy(World("swings", "It swings with 4 steps for each round, and gets shaken.", ((0, -1), (1, 0))), (0.3, 0.3)),
    Noisy(World("swings slowly", "The same with 8 steps for each round.", ((EIGHTH, -EIGHTH), (EIGHTH, EIGHTH))), (0.3, 0.3)),
    Noisy(World("fades", "It wanders, but a tenth is lost in every step.", ((0.9, 0), (0, 0))), (0.3, 0)),
)  # fmt: skip


def learn(polymers, noisy, seed=0):
    """The polymers with the best weights that were found, for signals of 3,000 steps."""
    return _searched(weighted(polymers), noisy, DRAWS, FIRST, STEPS, seed)


def improve(bench, noisy, seed=1):
    """Better weights, starting from those that they have. The signals are longer, so chance matters less."""
    return _searched(bench, noisy, 0, FIRST, LONG, seed)


def _searched(bench, noisy, draws, first, steps, seed):
    inside, outside = _shakes(noisy, steps, seed)
    best, error = np.zeros_like(bench.weights), np.zeros(len(bench))
    wires, numbers = np.ascontiguousarray(bench.wires, np.int32), noisy.world.packed()
    compiled(FAST / "noise.c").learn_all(
        *bench.packed(), pointer(wires), pointer(numbers), draws, ROUNDS, first, steps, START,
        *map(pointer, (inside, outside, best, error)),
    )  # fmt: skip
    return bench.with_weights(best)


def test(bench, noisy, seed=2):
    """The mean squared error of what each says about the next reading, for signals that it hasn't met."""
    inside, outside = _shakes(noisy, TEST, seed)
    error, numbers = np.zeros(len(bench)), noisy.world.packed()
    compiled(FAST / "noise.c").test_all(
        *bench.packed(), pointer(numbers), TEST, START, *map(pointer, (inside, outside, error))
    )
    return error


@dataclass
class Best:
    """What the best possible observer does: the Kalman filter.

    gain    how much of each surprise goes into the guess about the state
    error   the mean squared error of its guess about the next reading
    """

    gain: np.ndarray
    error: float


def best_guess(noisy):
    moves, shows = _matrices(noisy)
    shaken, spread = np.diag(np.square(noisy.shaken)), np.eye(2)
    for _ in range(20000):
        gain = moves @ spread @ shows.T / (shows @ spread @ shows.T + 1)
        spread = moves @ spread @ moves.T + shaken - gain @ (shows @ spread @ moves.T)
    return Best(gain, float((shows @ spread @ shows.T)[0, 0]))


def best_guess_tested(noisy, seed=2):
    """The mean squared error of the Kalman filter for the same signals that the polymers are tested with."""
    moves, shows = _matrices(noisy)
    gain = best_guess(noisy).gain
    inside, outside = _shakes(noisy, TEST, seed)
    off, total = np.zeros((2, 1)), 0.0  # how far its guess about the state is off
    for step in range(TEST):
        off = moves @ off - gain * ((shows @ off)[0, 0] + outside[step]) + inside[step][:, None]
        if step >= START:
            total += (shows @ off)[0, 0] ** 2
    return total / (TEST - START)


def _matrices(noisy):
    return np.array(noisy.world.moves, float), np.array([noisy.world.shown], float)


def _shakes(noisy, steps, seed):
    random = np.random.default_rng(seed)
    return random.normal(size=(steps, 2)) * noisy.shaken, random.normal(size=steps)
