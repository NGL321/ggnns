"""Shorten a drawing as far as it goes, without changing what the readout says."""

from research.given import OUTSIDE
from research.topology.drawing import draw


def shorten(polymer):
    """The shortest drawing of a polymer. None if nothing ever reaches the readout.

    A neuron that only adds can be merged into its neighbor if just one wire comes in, or just one goes out.
    The wires around it get longer instead, so all delays stay the same.
    """
    drawing = draw(polymer)
    while True:
        if _cut_loose_ends(drawing):
            continue
        if not drawing.into(drawing.readout) and drawing.readout not in OUTSIDE:
            return None
        if not any(_merge(drawing, point) for point in list(drawing.points)):
            drawing.__post_init__()
            return drawing


def _cut_loose_ends(drawing):
    """Take away what no signal reaches, and what doesn't lead to the readout."""
    reached = _spread(OUTSIDE, [(source, listener) for source, listener, _ in drawing.wires])
    matters = _spread([drawing.readout], [(listener, source) for source, listener, _ in drawing.wires])
    keep = reached & matters
    loose = [wire for wire in drawing.wires if wire[0] not in keep or wire[1] not in keep]
    for wire in loose:
        del drawing.wires[wire]
    for point in [point for point in drawing.points if point not in keep and point != drawing.readout]:
        del drawing.points[point]
        loose.append(point)
    return bool(loose)


def _spread(starts, hops):
    found, waiting = set(), list(starts)
    while waiting:
        point = waiting.pop()
        if point not in found:
            found.add(point)
            waiting += [end for start, end in hops if start == point]
    return found


def _merge(drawing, point):
    if drawing.points.get(point) != "sum":
        return False
    into, out_of = drawing.into(point), drawing.out_of(point)
    if any(source == point for source, _, _ in into):
        return False
    if point == drawing.readout:
        return _read_one_earlier(drawing, into, out_of)
    if len(into) == 1 and _is_plain(drawing.wires[into[0]]):
        first = drawing.wires.pop(into[0])
        for wire in out_of:
            drawing.add((into[0][0], *wire[1:]), _one_after_the_other(first, drawing.wires.pop(wire)))
    elif len(out_of) == 1 and _is_plain(drawing.wires[out_of[0]]):
        last = drawing.wires.pop(out_of[0])
        for wire in into:
            drawing.add((wire[0], *out_of[0][1:]), _one_after_the_other(drawing.wires.pop(wire), last))
    else:
        return False
    del drawing.points[point]
    return True


def _read_one_earlier(drawing, into, out_of):
    """If the readout only repeats another point, read that one."""
    if len(into) != 1 or not _is_plain(drawing.wires[into[0]]):
        return False
    ((delay, weight),) = drawing.wires[into[0]].items()
    drawing.later += delay
    drawing.flip *= weight
    if not out_of:
        del drawing.wires[into[0]], drawing.points[drawing.readout]
    drawing.readout = into[0][0]
    return True


def _is_plain(delays):
    return len(delays) == 1 and abs(next(iter(delays.values()))) == 1


def _one_after_the_other(first, second):
    result = {}
    for delay, weight in first.items():
        for more, other in second.items():
            result[delay + more] = result.get(delay + more, 0) + weight * other
    return {delay: weight for delay, weight in result.items() if weight}
