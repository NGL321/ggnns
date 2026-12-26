"""What a polymer means: everything that it says, for everything that can come in."""

from collections import defaultdict
from pathlib import Path

import numpy as np

from research.compiled import compiled, pointer
from research.packed import packed

FAST = Path(__file__).parent / "fast" / "hear.c"
STEPS = 44
RUNS = 600
UNIT = 1000  # signals are given in thousandths


def any_numbers(random, runs=RUNS, steps=STEPS):
    """[run, step, signal]: small and large numbers with three digits after the point. Some stay for a while, and some are
    often exactly 0 or 1."""
    signals = np.zeros((runs, steps, 2), np.int32)
    for run in range(runs):
        for signal in range(2):
            most = random.choice([1.2, 1.2, 2, 5, 40])
            values = random.integers(int(-most * UNIT), int(most * UNIT) + 1, steps)
            values = np.where(random.random(steps) < random.choice([0, 0.4]), UNIT, values)
            if run % 3 == 1:
                values = np.repeat(values, random.integers(1, 9, steps))[:steps]
            if run % 4 == 2:
                values = values * (random.random(steps) < 0.3)
            signals[run, :, signal] = values
    return signals


def whole_numbers(random, runs=RUNS, steps=STEPS):
    signals = np.round(any_numbers(random, runs, steps) / UNIT).astype(np.int32)
    return signals * UNIT


def on_or_off(random, runs=RUNS, steps=STEPS):
    signals = np.zeros((runs, steps, 2), np.int32)
    for run in range(runs):
        for signal in range(2):
            values = (random.random(steps) < random.choice([0.2, 0.5, 0.8])).astype(int)
            signals[run, :, signal] = (
                np.repeat(values, random.integers(1, 9, steps))[:steps] if run % 3 == 1 else values
            )
    return signals * UNIT


def meanings(polymers, signals):
    """A number for each polymer. Two that share it said the same at every step of all runs."""
    marks = np.zeros(len(polymers), np.uint64)
    runs, steps, _ = signals.shape
    signals = np.ascontiguousarray(signals, np.int32)
    compiled(FAST).mark_all(*packed(polymers), runs, steps, pointer(signals), UNIT, pointer(marks))
    return marks.tolist()


def alike(labels):
    """The places of all that share a label, one list for each label, in order."""
    groups = defaultdict(list)
    for place, label in enumerate(labels):
        groups[label].append(place)
    return list(groups.values())
