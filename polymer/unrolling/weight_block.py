"""A run of weights in a blueprint."""

from dataclasses import dataclass

import numpy as np


@dataclass
class WeightBlock:
    """Weights with neighboring IDs.

    count    how many
    values   what they are, or None to draw them at random
    fixed    True if they are never learned
    scale    how large the random ones are
    """

    count: int
    values: object = None
    fixed: object = False
    scale: float = 1.0

    def learned_count(self):
        return self.count - int(np.sum(np.broadcast_to(self.fixed, self.count)))

    def fill(self, random):
        """The values, drawn from `random` if they weren't given."""
        if self.values is None:
            return self.scale * random.normal(size=self.count)
        return np.broadcast_to(np.ravel(self.values).astype(float), self.count)
