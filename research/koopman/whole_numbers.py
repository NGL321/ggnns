"""Run a polymer exactly, with whole numbers of any size."""

from functools import cache

from research.given import STRONG, weights
from research.koopman.settings import SETTINGS


class Runner:
    """A polymer that starts at 0. A switch is on or off: a control above 0 closes it, and any other does nothing."""

    def __init__(self, polymer):
        matrix, switches = weights(polymer)
        neurons = len(switches)
        self.start = (0,) * neurons
        self.rows = []
        for row, is_switch in zip(matrix, switches):
            controls = [place for place, weight in enumerate(row) if is_switch and weight == -STRONG]
            wires = [(place, int(weight)) for place, weight in enumerate(row) if weight and place not in controls]
            self.rows.append((wires, bool(is_switch), controls))

    def step(self, state, setting):
        heard = (*state, *SETTINGS[setting], 1)
        after = []
        for wires, is_switch, controls in self.rows:
            total = sum(weight * heard[place] for place, weight in wires)
            if is_switch and (total < 0 or any(heard[place] > 0 for place in controls)):
                total = 0
            after.append(total)
        return tuple(after)

    @cache  # noqa: B019
    def readout(self, state, word):
        """What it says after hearing the word in this state."""
        for setting in word:
            state = self.step(state, setting)
        return state[0]
