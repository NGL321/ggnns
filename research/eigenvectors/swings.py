"""Does a polymer go back and forth?"""

import numpy as np
from polymers import Bench

STEPS, START, LATE = 144, 20, 48
TURNS = 6  # so many changes of direction near the end count as a rhythm


def swings(polymers):
    """{test: for every polymer, whether its output keeps turning back}. The tests are "nothing", and a tap
    or a held signal with the other signal off or on, such as ("tap", "A", "off")."""
    bench = Bench(polymers)
    times = np.arange(STEPS)
    off, on = np.zeros(STEPS), np.ones(STEPS)
    shapes = {"tap": (times == START) * 1.0, "hold": (times >= START) * 1.0}
    found = {"nothing": _keeps_turning(bench.run(off, off))}
    for name, played in shapes.items():
        for other_name, other in (("off", off), ("on", on)):
            found[name, "A", other_name] = _keeps_turning(bench.run(played, other))
            found[name, "B", other_name] = _keeps_turning(bench.run(other, played))
    return found


def _keeps_turning(outputs):
    late = outputs[:, -LATE:]
    size = np.maximum(1, np.abs(late).max(axis=1, keepdims=True))
    ways = np.where(np.abs(np.diff(late)) < 1e-9 * size, 0, np.sign(np.diff(late)))
    return np.array([np.count_nonzero(np.diff(way[way != 0])) >= TURNS for way in ways])


def only_while_held(found):
    """Polymers that are still by themselves and after a tap, but go back and forth while a signal is on."""
    still = ~found["nothing"] & ~found["tap", "A", "off"] & ~found["tap", "B", "off"]
    return still & np.any([some for test, some in found.items() if test[0] == "hold"], axis=0)
