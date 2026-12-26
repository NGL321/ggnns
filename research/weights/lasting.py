"""What's left of a short tap after a long time."""

import numpy as np

STEPS = 480
START = 20
WINDOW = 96
GONE, FADES, KEEPS, GROWS, EXPLODES = LASTING = ("gone", "fades", "keeps", "grows", "explodes")
EXACT = 1e-7  # a factor per step this close to 1 counts as 1


def lasting(bench):
    """For each polymer: what a tap of A or B leaves, with the other signal off or on. The one that lasts longest counts.

    gone      nothing after 480 steps, down to a billionth
    fades     it gets smaller by a constant factor
    keeps     it stays as large as it is
    grows     it grows, but slower and slower in proportion, like a count
    explodes  it grows by a constant factor
    """
    off, steady, tap = np.zeros(STEPS), np.ones(STEPS), np.zeros(STEPS)
    tap[START] = 1
    found = np.zeros(len(bench), int)
    for other in (off, steady):
        for tapped, plain in (((tap, other), (off, other)), ((other, tap), (other, off))):
            left = np.abs(bench.run(*tapped) - bench.run(*plain))
            found = np.maximum(found, _name(left))
    return np.array(LASTING)[found]


def _name(left):
    early, middle, late = (left[:, STEPS - back * WINDOW :][:, :WINDOW].max(axis=1) for back in (3, 2, 1))
    small = 1e-9 * np.maximum(1, left.max(axis=1))
    with np.errstate(divide="ignore", invalid="ignore"):
        per_step = (late / middle) ** (1 / WINDOW)
        before = (middle / early) ** (1 / WINDOW)
    names = np.full(len(left), LASTING.index(KEEPS))
    names[per_step < 1 - EXACT] = LASTING.index(FADES)
    more = per_step > 1 + EXACT
    names[more] = np.where(per_step[more] - 1 > 0.8 * (before[more] - 1), LASTING.index(EXPLODES), LASTING.index(GROWS))
    names[late >= 1e11] = LASTING.index(EXPLODES)
    names[late < small] = LASTING.index(GONE)
    return names
