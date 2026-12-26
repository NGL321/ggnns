"""A net that can be redrawn."""

from itertools import permutations

from research.categories.net import add_rows, packed
from research.categories.rational import ZERO, loop, multiply


class Sketch:
    """readout  a packed row
    gates    {number: (signal, controls)}, all of them packed rows
    """

    def __init__(self, readout, gates):
        self.readout = readout
        self.gates = dict(gates)

    def redraw(self, change):
        """Replaces every row by change(row)."""
        self.readout = packed(change(dict(self.readout)))
        for gate, (signal, controls) in self.gates.items():
            self.gates[gate] = (
                packed(change(dict(signal))),
                frozenset({packed(change(dict(row))) for row in controls} - {()}),
            )

    def replace(self, gate, row):
        """Everyone who heard this switch hears the row instead. If the switch is in the row itself, the loop is worked out."""
        row = dict(row)
        back = row.pop(gate, ZERO)
        if back != ZERO:
            row = {source: multiply(loop(back), value) for source, value in row.items()}
        del self.gates[gate]
        self.redraw(
            lambda one: add_rows({s: v for s, v in one.items() if s != gate}, row, one[gate]) if gate in one else one
        )

    def heard_by(self, gate):
        signal, controls = self.gates[gate]
        return {source for row in (signal, *controls) for source, _ in row}

    def drawing(self):
        """The same for all that only differ in the numbers of their switches. Switches that nobody hears are left out."""
        heard = set()
        line = [source for source, _ in self.readout if source in self.gates]
        for gate in line:
            if gate not in heard:
                heard.add(gate)
                line += [source for source in self.heard_by(gate) if source in self.gates]
        return min((self._numbered(order) for order in permutations(sorted(heard))), key=repr)

    def _numbered(self, order):
        numbers = {gate: place for place, gate in enumerate(order)}

        def change(row):
            return packed({numbers.get(source, source): value for source, value in row})

        gates = (
            (change(self.gates[gate][0]), tuple(sorted(map(change, self.gates[gate][1]), key=repr))) for gate in order
        )
        return change(self.readout), tuple(gates)


def sketch_of(drawing):
    readout, gates = drawing
    return Sketch(readout, {number: (signal, frozenset(controls)) for number, (signal, controls) in enumerate(gates)})
