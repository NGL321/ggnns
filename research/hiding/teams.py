"""Hide many parts by letting them share neurons: a team plays each neuron of a part, and every neuron is in several teams."""

from dataclasses import dataclass

import numpy as np
from scipy.sparse import csr_array

from research.hiding.crowd import Crowd

TEAM = 10  # neurons in a team
HEARS, SPEAKS = 0.8, 0.5  # each member hears by up to this much less or more than usual, and speaks so too
CLUTTER = 0.01  # between all neurons, compared with a wire of a part. A wire between two teams is 1/10 for each pair


@dataclass
class Shared:
    """One network of on/off neurons that does the job of all parts."""

    crowd: Crowd
    member: np.ndarray  # neurons × teams: who's in which
    between: np.ndarray  # neurons × neurons
    outside: np.ndarray  # neurons × signals

    def says(self, on):
        """What the teams say at every step: 1 if more than half of the members are on."""
        return csr_array(on, dtype=np.float32) @ self.member.astype(np.float32) > TEAM / 2


def share(crowd, neurons, draw):
    """Each member hears what its team should hear, and says its share of what the team says.

    Everybody also inhibits everybody a little. That takes away what a team hears from the members it shares with
    others, on average.
    """
    member = np.zeros((neurons, crowd.neurons), bool)
    for team in range(crowd.neurons):
        member[draw.choice(neurons, TEAM, replace=False), team] = True
    hears = member * _around_one(HEARS, member.shape, draw)
    speaks = member * _around_one(SPEAKS, member.shape, draw)
    speaks = speaks / speaks.sum(axis=0) - 1 / neurons
    clutter = CLUTTER * draw.standard_normal((neurons, neurons))
    between = hears @ crowd.between @ speaks.T + clutter
    return Shared(crowd, member, between.astype(np.float32), (hears @ crowd.outside).astype(np.float32))


def _around_one(least, shape, draw):
    return least ** draw.uniform(-1, 1, shape)
