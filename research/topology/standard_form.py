"""One form for all drawings that differ only by moving neurons in time and turning them over."""

from itertools import permutations

from research.given import OUTSIDE

WIRE = ("wire",)  # the readout is a signal, passed on


def standard_form(drawing):
    """Equal for two drawings if one becomes the other by

    - numbering the neurons in another way, or calling A B and B A,
    - moving a neuron or a signal in time: every wire into it gets longer, and every wire out of it shorter,
    - turning a neuron or a signal over: its sign flips, and so do all its wires. A switch can't be turned over.

    The form is ((kinds), (wires)), and a wire is (source, listener, role, ((delay, weight), ...)).
    What is left of the delays and the signs is what you pick up on the way round each hole.
    """
    if drawing.readout in OUTSIDE:
        return WIRE
    others = [point for point in drawing.points if point != drawing.readout]
    return min(
        _write(drawing, (drawing.readout, *order), swap) for order in permutations(others) for swap in _swaps(drawing)
    )


def _swaps(drawing):
    heard = [name for name in drawing.signals if name != "on"]
    return {("A",): [False], ("B",): [True], ("A", "B"): [False, True]}.get(tuple(heard), [False])


def _write(drawing, order, swap):
    names = {"A": "B", "B": "A"} if swap else {}
    index = {point: place for place, point in enumerate(order)}
    index |= {name: len(order) + OUTSIDE.index(names.get(name, name)) for name in drawing.signals}
    wires = sorted(drawing.wires, key=lambda wire: (index[wire[0]], index[wire[1]], wire[2]))
    first = {wire: min(drawing.wires[wire].items()) for wire in wires}
    pinned = [point for point in order if drawing.points[point] == "switch"] or [order[0]]
    time = _spread(wires, {order[0]: 0}, lambda wire, here, forward: here + first[wire][0] * (1 if forward else -1))
    side = _spread(wires, dict.fromkeys(pinned, 1), lambda wire, here, _: here if first[wire][1] > 0 else -here)
    written = tuple(
        (
            index[source],
            index[listener],
            role,
            tuple(
                sorted(
                    (delay + time[source] - time[listener], weight * side[source] * side[listener])
                    for delay, weight in drawing.wires[source, listener, role].items()
                )
            ),
        )
        for source, listener, role in wires
    )
    return tuple(drawing.points[point] for point in order), written


def _spread(wires, known, across):
    """Give every point a value so that the first wire that reaches it has nothing left to pick up."""
    known, grown = dict(known), True
    while grown:
        grown = False
        for wire in wires:
            source, listener, _ = wire
            if (source in known) == (listener in known):
                continue
            if source in known:
                known[listener] = across(wire, known[source], True)
            else:
                known[source] = across(wire, known[listener], False)
            grown = True
            break
    return known
