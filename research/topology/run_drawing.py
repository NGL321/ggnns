"""Run a drawing, with its long wires. This is only for checking that shortening changes nothing."""

from research.given import STRONG


def run_drawing(drawing, signals):
    """What the original polymer says at every step, according to its shortened drawing.

    signals    {"A": [...], "B": [...]}, one whole number per step. The steady push is added
    """
    steps = len(signals["A"])
    values = {**signals, "on": [1] * steps, **{point: [0] * steps for point in drawing.points}}
    for step in range(steps):
        for point, kind in drawing.points.items():
            heard = sum(
                values[source][step - delay] * weight * (-int(STRONG) if role == "control" else 1)
                for source, listener, role in drawing.wires
                if listener == point
                for delay, weight in drawing.wires[source, listener, role].items()
                if step >= delay
            )
            values[point][step] = max(heard, 0) if kind == "switch" else heard
    said = values[drawing.readout]
    return [drawing.flip * said[step - drawing.later] if step >= drawing.later else 0 for step in range(steps)]
