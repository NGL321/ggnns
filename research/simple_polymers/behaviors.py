"""What polymers do, found by testing them."""

import numpy as np
from endings import WINDOW, ending
from run import Bench

STEPS = 144
START = 20
FAR = 3e4  # a tap that ends up larger than this has run away
HELD = {"level", "echo", "rhythm", "growth"}


def find_behaviors(polymers, strict=False, bench=None):
    """A set of behaviors for every polymer. `strict`: see Bench. A bench of your own can run them with other weights.

    silent         nothing that A or B does gets through
    runs away      a short tap grows without end, faster and faster
    level          a tap leaves a constant amount behind
    echo           a tap keeps coming back, and a signal that stays on piles up
    rhythm         a tap leaves something that goes back and forth, and nothing piles up
    growth         a tap leaves something that keeps growing steadily
    gated          one signal decides whether another is heard at all
    gated memory   one signal decides whether another is remembered
    change         it responds when a signal comes on, and stops while the signal stays on
    chooses        with both signals on, what it says depends on which came first
    own rhythm     it goes back and forth with no signal at all, only a steady push
    passes         none of these: signals go through, are added, and are gone
    """
    bench = bench or Bench(polymers, strict)
    off, steady = np.zeros(STEPS), np.ones(STEPS)
    step, tap = _between(START, STEPS), _between(START, START + 1)
    alone = bench.run(off, off)

    taps, steps = {}, {}
    for signal in "AB":
        for other in (off, steady):
            play = _player(bench, signal, other)
            key = signal, other is steady
            taps[key] = play(tap) - play(off)
            steps[key] = play(step) - play(off)

    ran_away = _runs_away(bench)
    chooses = _chooses(bench)
    own_rhythm = ending(alone) == "rhythm"

    after_step = {key: _name(some) for key, some in steps.items()}
    after_tap = {key: _name(some) for key, some in taps.items()}
    for key, names in after_tap.items():
        names[(names == "rhythm") & (after_step[key] == "growth")] = "echo"
    found = []
    for number in range(len(polymers)):
        tapped = {key: names[number] for key, names in after_tap.items()}
        stepped = {key: names[number] for key, names in after_step.items()}
        if {*tapped.values(), *stepped.values()} == {"nothing"}:
            found.append({"silent"})
        elif ran_away[number]:
            found.append({"runs away"})
        else:
            tags = _compare(tapped, stepped)
            if chooses[number] and not {tapped["A", False], tapped["B", False]} & HELD:
                tags.add("chooses")
            if own_rhythm[number]:
                tags.add("own rhythm")
            found.append(tags or {"passes"})
    return found


def _between(start, end):
    times = np.arange(STEPS)
    return ((times >= start) & (times < end)) * 1.0


def _player(bench, signal, other):
    return (lambda values: bench.run(values, other)) if signal == "A" else (lambda values: bench.run(other, values))


def _name(difference):
    """How the difference that a signal makes ends, or "nothing" if there is none at all."""
    return np.where(np.abs(difference).max(axis=1) < 1e-9, "nothing", ending(difference)).astype(object)


def _compare(tapped, stepped):
    tags = {name for name in tapped.values() if name in HELD}
    if not tags and {*stepped.values()} - {"nothing"} <= {"zero"}:
        tags.add("change")
    pairs = [(names[signal, False], names[signal, True]) for names in (tapped, stepped) for signal in "AB"]
    if any((one in HELD) != (other in HELD) for one, other in pairs[:2]):
        tags.add("gated memory")
    elif any((one == "nothing") != (other == "nothing") for one, other in pairs):
        tags.add("gated")
    return tags


def _runs_away(bench):
    short, off = _between(0, 3), np.zeros(STEPS)
    runs = [bench.run(a, b) for a, b in ((short, off), (off, short), (short, short), (off, off))]
    return np.max([np.abs(run).max(axis=1) for run in runs], axis=0) > FAR


def _chooses(bench):
    """Settled with both signals on, but not in the same place. How long a signal was on may not matter."""

    def late(signal):
        return signal[:, -WINDOW:]

    def differ(one, other):
        return np.abs(late(one) - late(other)).max(axis=1) > 1e-6 * np.maximum(1, np.abs(late(one)).max(axis=1))

    off, early, later = np.zeros(STEPS), _between(0, STEPS), _between(START, STEPS)
    much_later = _between(WINDOW, STEPS)
    a_first, b_first = bench.run(early, later), bench.run(later, early)
    counts = differ(bench.run(early, off), bench.run(much_later, off))
    counts |= differ(bench.run(off, early), bench.run(off, much_later))
    settled = np.isin(ending(a_first), ("zero", "level")) & np.isin(ending(b_first), ("zero", "level"))
    return differ(a_first, b_first) & settled & ~counts
