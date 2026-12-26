"""Small worlds to control. Each has a state of up to two numbers. It hears one push and shows one reading."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class World:
    """state(t+1) = moves @ state(t) + pushed * (push from the controller + push from outside)
    reading(t) = shown @ state(t)
    """

    name: str
    says: str
    moves: tuple
    pushed: tuple = (1, 0)
    shown: tuple = (1, 0)

    def packed(self):
        return np.array([*np.ravel(self.moves), *self.pushed, *self.shown], float)


WORLDS = (
    World("obeys", "It does what it's told, one step later.", ((0, 0), (0, 0))),
    World("adds up", "Every push moves it, and it stays there, like a boat on a calm lake.", ((1, 0), (0, 0))),
    World("swings", "It swings by itself, four steps for each round.", ((0, -1), (1, 0))),
    World("has a mass", "A push changes its speed, and it keeps moving.", ((1, 1), (0, 1)), (0, 1)),
    World("runs away", "Whatever it is off by grows by half in every step.", ((1.5, 0), (0, 0))),
)
NONE, STEADY, RAMP, SWING_2, SWING_3, SWING_4, SWING_6, BOTH = PUSHES = (
    "nothing", "a steady push", "a push that grows", "a swing of 2 steps", "a swing of 3 steps", "a swing of 4 steps",
    "a swing of 6 steps", "a steady push and a swing of 4 steps",
)  # fmt: skip
ROUND = {SWING_2: 2, SWING_3: 3, SWING_4: 4, SWING_6: 6, BOTH: 4}


def episode(push, segments, steps, random):
    """(push from outside, kick) at every step. At the start of each segment, the push changes and the world gets a kick."""
    pushes, times = np.zeros((segments, steps)), np.arange(steps)
    size = random.uniform(-1, 1, (segments, 2, 1))
    if push == STEADY:
        pushes += size[:, 0]
    if push == RAMP:
        pushes += size[:, 0] + size[:, 1] * 4 * times / steps
    if push == BOTH:
        pushes += random.uniform(-1, 1, (segments, 1))
    if push in ROUND:
        angle = 2 * np.pi * times / ROUND[push]
        pushes += size[:, 0] * np.cos(angle) + size[:, 1] * np.sin(angle)
    kicks = np.zeros((segments, steps))
    kicks[:, 0] = random.uniform(-1, 1, segments)
    return pushes.ravel(), kicks.ravel()
