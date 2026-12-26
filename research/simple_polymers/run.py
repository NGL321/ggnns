"""Run many polymers at once."""

import numpy as np
from wires import STRONG, weights

CEILING = 1e12  # keeps polymers that run away within what numbers can hold


class Bench:
    """Polymers side by side, all hearing the same signals.

    A control pushes its switch with -20. If `strict`, a switch is on or off instead: a control above 0 closes it,
    and any other does nothing. The two differ where a control goes below 0, or a signal above 20.
    """

    def __init__(self, polymers, strict=False):
        pairs = [weights(polymer) for polymer in polymers]
        most = max(len(switches) for _, switches in pairs)
        self.matrices = np.zeros((len(pairs), most, most + 3))
        self.switches = np.zeros((len(pairs), most), bool)
        for number, (matrix, switches) in enumerate(pairs):
            neurons = len(switches)
            self.matrices[number, :neurons, :neurons] = matrix[:, :neurons]
            self.matrices[number, :neurons, most:] = matrix[:, neurons:]
            self.switches[number, :neurons] = switches
        self.controls = (self.matrices == -STRONG) & strict
        self.matrices[self.controls] = 0

    def run(self, a, b):
        """What the first monomer says at every step, one row per polymer. All neurons start at 0."""
        number, neurons, _ = self.matrices.shape
        values, history = np.zeros((number, neurons)), np.zeros((number, len(a)))
        for step, outside in enumerate(zip(a, b)):
            heard = np.concatenate([values, np.broadcast_to([*outside, 1.0], (number, 3))], axis=1)
            values = np.einsum("pij,pj->pi", self.matrices, heard)
            shut = (self.controls & (heard[:, None, :] > 0)).any(axis=2)
            values = np.where(self.switches, np.where(shut, 0, np.maximum(values, 0)), values).clip(-CEILING, CEILING)
            history[:, step] = values[:, 0]
        return history
