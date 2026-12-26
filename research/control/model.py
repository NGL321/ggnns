"""Is there a model of the world's push inside a controller? Cut it off, tell it that everything is fine, and see whether it
goes on doing what would be needed.
"""

import numpy as np

from research.control.hold import film
from research.control.worlds import episode

SETTLE = 3000
ALONE = 400
ENOUGH = 1e-2


def goes_on(bench, world, push, tries=5, seed=3):
    """For each polymer: how often it still cancels the push from outside for a long time after it was cut off."""
    random = np.random.default_rng(seed)
    count = np.zeros(len(bench))
    for _ in range(tries):
        pushes, kicks = episode(push, 1, SETTLE + ALONE, random)
        _, said = film(bench, world, pushes, kicks, cut=SETTLE)
        # what it says at a step reaches the world together with the push of the next one
        needed = -pushes[SETTLE + 1 :]
        count += np.abs(said[:, SETTLE:-1] - needed).max(axis=1) < ENOUGH
    return count / tries
