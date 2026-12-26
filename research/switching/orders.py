"""What the switches of a polymer could do at most, in any order: all products of its frames."""

from itertools import product

import numpy as np

from research.given import weights
from research.switching.film import frame, wires_between_neurons
from research.switching.growth import largest_eigenvalue


def all_frames(polymer):
    """One matrix for every way to hold switches shut, without repeats."""
    wires = wires_between_neurons(polymer)
    switches = np.flatnonzero(weights(polymer)[1])
    some = [
        frame(wires, sum(1 << int(row) for row, shut in zip(switches, which) if shut))
        for which in product((0, 1), repeat=len(switches))
    ]
    return list({one.tobytes(): one for one in some}.values())


def ceiling(frames, most=20000):
    """(largest eigenvalue of a single frame, largest one of any product, True if those were all products there are).

    Only for frames of which none grows. If the products are finitely many, the answer holds for films of any length.
    """
    single = max(map(largest_eigenvalue, frames))
    known = {one.tobytes(): one for one in frames}
    fresh = list(known.values())
    while fresh and len(known) < most:
        layer = []
        for one in fresh:
            for other in frames:
                longer = other @ one
                if longer.tobytes() not in known:
                    known[longer.tobytes()] = longer
                    layer.append(longer)
        fresh = layer
    sizes = np.abs(np.linalg.eigvals(np.array(list(known.values()), float))).max()
    return single, float(sizes), not fresh
