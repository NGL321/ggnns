"""What's left of a short tap after a long time."""

import numpy as np

STEPS = 1440
START = 20
WINDOW = 96  # a whole number of rounds for most rhythms
APART = STEPS // 3  # looked at three times, so many steps apart
GONE, FADES, KEEPS, GROWS, EXPLODES = LASTING = ("gone", "fades", "keeps", "grows", "explodes")
EXACT = 1e-7  # a factor per step this close to 1 counts as 1


def lasting(bench):
    """For each polymer: what a tap of A or B leaves, with the other signal off or on. The one that lasts longest counts.

    gone      nothing after 1,440 steps, down to a billionth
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
            with_tap, without = bench.run(*tapped), bench.run(*plain)
            found = np.maximum(
                found, _name(np.abs(with_tap - without), np.maximum(np.abs(with_tap), np.abs(without)).max(axis=1))
            )
    return np.array(LASTING)[found]


def _name(left, largest):
    """`left` is the difference that the tap makes at every step, and `largest` the largest value that came up. Sums of large
    numbers are rounded, so a difference that's tiny next to them doesn't count."""
    early, middle, late = (left[:, end - WINDOW : end].max(axis=1) for end in (APART, 2 * APART, STEPS))
    small = 1e-9 * np.maximum(1, largest)
    with np.errstate(divide="ignore", invalid="ignore"):
        per_step = (late / middle) ** (1 / APART)
        before = (middle / early) ** (1 / APART)
    names = np.full(len(left), LASTING.index(KEEPS))
    names[per_step < 1 - EXACT] = LASTING.index(FADES)
    more = per_step > 1 + EXACT
    names[more] = np.where(per_step[more] - 1 > 0.8 * (before[more] - 1), LASTING.index(EXPLODES), LASTING.index(GROWS))
    names[late < small] = LASTING.index(GONE)
    names[(largest >= 1e11) & (left.max(axis=1) > small)] = LASTING.index(EXPLODES)
    return names
