"""What the signs of the weights settle, whatever their sizes: `python turn_dials.py`."""

from collections import Counter

import numpy as np
from characteristic import characteristic
from degree import DEGREES
from graph import graph
from laplacian import laplacian
from loops import dials, loop_groups
from polymers import census
from roots import roots

DRAWS = 60  # so many sets of sizes for every polymer
SPREAD = 3.0  # each weight is between 1/3 and 3
SEED = 1
TINY = 1e-6


def kinds(values):
    """How many eigenvalues are 0, positive, negative and complex, for every row of values."""
    gone = np.abs(values) < TINY
    turning = ~gone & (np.abs(values.imag) > TINY * np.maximum(1, np.abs(values)))
    straight = ~gone & ~turning
    return np.stack(
        [some.sum(axis=-1) for some in (gone, straight & (values.real > 0), straight & (values.real < 0), turning)],
        axis=-1,
    )


def by_loops(matrices, groups):
    """All eigenvalues of every matrix, one group of loops at a time, so that rounding can't mix them up."""
    alone = sorted({*range(matrices.shape[-1])} - {neuron for group in groups for neuron in group})
    values = [matrices[:, alone, alone]]
    values += [np.linalg.eigvals(matrices[np.ix_(range(len(matrices)), group, group)]) for group in groups]
    return np.concatenate(values, axis=1).astype(complex)


def settled_by_signs(polymer, count, random):
    """Is every eigenvalue of the same kind for all sizes that were tried?

    For degrees counted once, the kinds are those of one step. For the others, real or complex is enough.
    """
    _, matrix, signals = graph(polymer)
    tried = matrix * np.exp(random.uniform(-np.log(SPREAD), np.log(SPREAD), (DRAWS, *matrix.shape)))
    if count == "once":
        matrix, tried = matrix[signals:, signals:], tried[:, signals:, signals:]
    else:
        matrix, tried = laplacian(matrix, signals, count), laplacian(tried, signals, count)
    exact = np.array([root for root, often in roots(characteristic(matrix)) for _ in range(often)])
    found, expected = kinds(by_loops(tried, loop_groups(matrix))), kinds(exact)
    if count == "once":
        return bool((found == expected).all())
    return bool(((found[:, -1] > 0) == (expected[-1] > 0)).all())


if __name__ == "__main__":
    settled, number = Counter(), Counter()
    polymers = [polymer for rows in census(3).values() for polymer, _, _ in rows]
    for place, polymer in enumerate(polymers):
        free = dials(graph(polymer)[1])
        number[free] += 1
        for count in DEGREES:
            settled[count, free] += settled_by_signs(polymer, count, np.random.default_rng([SEED, place]))
    print("Polymers whose eigenvalues are of the same kind for all sizes of the weights that were tried")
    for free in sorted(number):
        shares = ", ".join(f"{count} {settled[count, free]} of {number[free]}" for count in DEGREES)
        print(f"  {free} dials: degree counted {shares}")
    for count in DEGREES:
        print(f"  all, counted {count}: {sum(settled[count, free] for free in number)} of {len(polymers)}")
