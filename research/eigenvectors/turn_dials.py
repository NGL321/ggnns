"""What the signs of the weights settle, whatever their sizes: `python turn_dials.py`."""

from collections import Counter

import numpy as np
from characteristic import characteristic
from graph import graph
from laplacian import laplacian
from loops import dials, loop_groups
from polymers import census
from roots import roots

DRAWS = 60  # so many sets of sizes for every polymer
SPREAD = 3.0  # each weight is between 1/3 and 3
TINY = 1e-6


def kinds(values):
    """How many eigenvalues are 0, positive, negative and complex."""
    values = np.array(values)
    gone = np.abs(values) < TINY
    turning = ~gone & (np.abs(values.imag) > TINY * np.maximum(1, np.abs(values)))
    return tuple(int(some.sum()) for some in (gone, ~gone & ~turning & (values.real > 0),
                                              ~gone & ~turning & (values.real < 0), turning))  # fmt: skip


def by_loops(matrix):
    """All eigenvalues, one group of loops at a time, so that rounding can't mix them up."""
    groups = loop_groups(matrix)
    alone = sorted({*range(len(matrix))} - {neuron for group in groups for neuron in group})
    values = [np.array([matrix[neuron, neuron]]) for neuron in alone]
    values += [np.linalg.eigvals(matrix[np.ix_(group, group)]) for group in groups]
    return np.concatenate(values).astype(complex)


def settled_by_signs(polymer, count, random):
    """Is every eigenvalue of the same kind for all sizes that were tried?

    For degrees counted once, the kinds are those of one step. For the others, real or complex is enough.
    """
    _, matrix, signals = graph(polymer)

    def label(some):
        if count == "once":
            return kinds(by_loops(some[signals:, signals:]))
        return kinds(by_loops(laplacian(some, signals, count)))[-1] > 0

    if count == "once":
        exact = kinds([root for root, often in roots(characteristic(matrix[signals:, signals:])) for _ in range(often)])
    else:
        exact = label(matrix)
    sizes = (np.exp(random.uniform(-np.log(SPREAD), np.log(SPREAD), matrix.shape)) for _ in range(DRAWS))
    return all(label(matrix * size) == exact for size in sizes)


if __name__ == "__main__":
    random = np.random.default_rng(1)
    settled, number = Counter(), Counter()
    for size, rows in census(3).items():
        for polymer, _, _ in rows:
            if size == 3 and random.random() > 0.15:
                continue  # every seventh or so of the large ones is enough
            free = dials(graph(polymer)[1])
            number[free] += 1
            for count in ("once", "in", "out"):
                settled[count, free] += settled_by_signs(polymer, count, random)
    print("Polymers whose eigenvalues are of the same kind for all sizes of the weights that were tried")
    for free in sorted(number):
        shares = ", ".join(f"{count} {settled[count, free]} of {number[free]}" for count in ("once", "in", "out"))
        print(f"  {free} dials: degree counted {shares}")
    for count in ("once", "in", "out"):
        print(f"  all, counted {count}: {sum(settled[count, free] for free in number)} of {sum(number.values())}")
