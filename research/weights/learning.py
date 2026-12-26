"""A first look at learning: one weight is wrong, everything else is right. Does the slope of the loss lead back?

The loss is the mean squared distance between what a polymer says and what it would say with the right weight.
"""

from ctypes import c_double

import numpy as np

from research.compiled import compiled, pointer
from research.weights.walls import STRENGTHS
from research.weights.weighted import FAST

WORDS, STEPS = 16, 48
STRICT, GRADED = 0.0, 0.1  # how soft the step of a switch is


def words(random, count=WORDS, steps=STEPS):
    """[word, step, 3]: A and B stay on or off for one to five steps at a time. The third signal is the steady push."""
    result = np.ones((count, steps, 3))
    for word in range(count):
        for signal in range(2):
            held = np.repeat((random.random(steps) < 0.5).astype(float), random.integers(1, 6, steps))
            result[word, :, signal] = held[:steps]
    return result


def losses(bench, wires, signals, softness=STRICT, strengths=STRENGTHS):
    """[polymer, strength]: the loss, and its slope as gradients see it."""
    loss, slope = np.zeros((len(bench), len(strengths))), np.zeros((len(bench), len(strengths)))
    kept = [np.ascontiguousarray(one, float) for one in (strengths, signals)]
    listeners = np.ascontiguousarray(wires, np.int32)
    compiled(FAST / "learning.c").loss_all(
        *bench.packed(), pointer(listeners), len(strengths), pointer(kept[0]), c_double(softness),
        *signals.shape[:2], pointer(kept[1]), pointer(loss), pointer(slope),
    )  # fmt: skip
    return loss, slope


def finds_back(slope, strengths=STRENGTHS):
    """[polymer, strength]: whether small steps downhill lead from here to a strength of 1."""
    below = strengths < 1
    right_way = np.where(below, slope < 0, slope > 0)
    arrives = np.zeros_like(right_way)
    arrives[:, below] = np.logical_and.accumulate(right_way[:, below][:, ::-1], axis=1)[:, ::-1]
    arrives[:, ~below] = np.logical_and.accumulate(right_way[:, ~below], axis=1)
    return arrives



def sees_nothing(loss, slope):
    """[polymer, strength]: the polymer says something wrong, but the slope is exactly 0, so there's no way to tell where to go."""
    return (loss > 1e-12) & (slope == 0)
