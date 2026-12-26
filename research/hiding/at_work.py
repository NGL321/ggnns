"""Watch on/off neurons at work, one step after another."""

import numpy as np

from research.hiding.part import LEVEL


def at_work(between, outside, heard, most=1.0):
    """steps × neurons: who is on. Stops early once more than this share of all neurons is on."""
    listeners = between.T.copy()  # one row for each sender
    on = np.zeros((len(heard), len(between)), bool)
    now = np.zeros(0, int)
    for step, signals in enumerate(heard @ outside.T):
        on[step] = listeners[now].sum(axis=0) + signals > LEVEL
        now = np.flatnonzero(on[step])
        if len(now) > most * len(between):
            return on[: step + 1]
    return on
