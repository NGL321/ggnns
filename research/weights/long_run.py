"""What a polymer ends up doing while a setting of A and B is held for thousands of steps."""

from dataclasses import dataclass

import numpy as np

from research.compiled import compiled, pointer
from research.weights.weighted import FAST

ENDS = ("rest", "rhythm", "chaos", "unclear", "grows", "runs away")
REST, RHYTHM, CHAOS, UNCLEAR, GROWS, RUNS_AWAY = range(6)


@dataclass
class LongRun:
    """All of them are [polymer, setting], for nothing, A, B, and both.

    ends     a place in ENDS. Chaos: it stays in bounds, never repeats, and small differences grow
    lengths  steps of a rhythm
    factors  the logarithm of how much a small difference grows per step, where there's neither rest nor rhythm
    """

    ends: np.ndarray
    lengths: np.ndarray
    factors: np.ndarray


def long_run(bench):
    shape = len(bench), 4
    ends, lengths, factors = np.zeros(shape, np.int32), np.zeros(shape, np.int32), np.zeros(shape)
    compiled(FAST / "long_run.c").settle_all(*bench.packed(), *map(pointer, (ends, lengths, factors)))
    return LongRun(ends, lengths, factors)
