"""What every wire of a sketch carries, and what every switch says, for a few hundred random signals."""

from functools import cache
from pathlib import Path

import numpy as np

from research.categories.meaning import STEPS, UNIT, any_numbers
from research.categories.net import START
from research.categories.rational import first_step, series
from research.compiled import compiled, pointer

FAST = Path(__file__).parent / "fast" / "sketch.c"
LONGEST = 24  # as in fast/sketch.c
RUNS = 240


@cache
def _signals():
    return np.ascontiguousarray(any_numbers(np.random.default_rng(7), RUNS, STEPS), np.int32)


class Trial:
    """carried  {(row, source): [run, step]}, where a row is "readout", (switch, None) for a signal, or (switch, control)
    said     {switch: [run, step]}
    """

    def __init__(self, sketch):
        rows = {"readout": sketch.readout}
        for gate, (signal, controls) in sketch.gates.items():
            rows[gate, None] = signal
            rows |= {(gate, control): control for control in controls}
        places = {gate: place for place, gate in enumerate(sketch.gates)}
        sources = {"A": 0, "B": 1, START: 2} | {gate: 3 + place for gate, place in places.items()}
        wires = [(name, source, value) for name, row in rows.items() for source, value in row]
        names = list(rows)
        above, below = (np.zeros((len(wires) + 1, LONGEST), np.int64) for _ in range(2))
        for place, (_, _, (top, bottom)) in enumerate(wires):
            above[place, : len(top)], below[place, : len(bottom)] = top, bottom
        ints = [
            np.array(one, np.int32)
            for one in (
                [sources[source] for _, source, _ in wires] or [0],
                [names.index(name) for name, _, _ in wires] or [0],
                [-1 if name == "readout" else places[name[0]] for name in names],
                [int(name != "readout" and name[1] is not None) for name in names],
                [places[gate] for gate in in_order(sketch.gates)] or [0],
            )
        ]
        carried, said = np.zeros((len(wires) + 1, RUNS, STEPS)), np.zeros((len(places) + 1, RUNS, STEPS))
        start, into, gate_of, is_control, order = map(pointer, ints)
        compiled(FAST).run_sketch(
            len(wires), start, into, pointer(above), pointer(below), len(names), gate_of, is_control,
            len(places), order, RUNS, pointer(_signals()), UNIT, pointer(carried), pointer(said),
        )  # fmt: skip
        self.carried = {(name, source): carried[place] for place, (name, source, _) in enumerate(wires)}
        self.said = {gate: said[place] for gate, place in places.items()}

    def total(self, row, content):
        """The sum of a row at every step. `row` is its name, and `content` what it holds."""
        return sum((self.carried[row, source] for source, _ in content), np.zeros((RUNS, STEPS)))

    def run(self, row):
        """The sum of a row that isn't in the sketch."""
        total = np.zeros((RUNS, STEPS))
        for source, value in row:
            said = self.said[source] if source in self.said else _outside(source)
            coming = np.array(series(value, STEPS), float)
            total += said @ np.array(
                [[coming[to - at] if to >= at else 0 for to in range(STEPS)] for at in range(STEPS)]
            )
        return total


def _outside(source):
    if source == START:
        pulse = np.zeros((RUNS, STEPS))
        pulse[:, 0] = UNIT
        return pulse
    return _signals()[:, :, "AB".index(source)].astype(float)


def in_order(gates):
    """A switch can hear another one within the same step once delays have been moved. Then the other one comes first."""
    at_once = {
        gate: {
            source for row in (signal, *controls) for source, value in row if source in gates and not first_step(value)
        }
        for gate, (signal, controls) in gates.items()
    }
    order = []
    while len(order) < len(gates):
        order.append(next(gate for gate in gates if gate not in order and at_once[gate] <= set(order)))
    return order
