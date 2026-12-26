"""Can this wiring keep this world from running away? For wirings without a switch, eigenvalues tell.

One step of the world and the polymer together is one matrix. If all its eigenvalues are smaller than 1, everything dies out, and
how fast depends on the largest. So this looks for weights that make the largest one as small as possible.
"""

import numpy as np

from research.control.exact import joined

DRAWS, ROUNDS, TRIES, KEPT = 3000, 40, 40, 4
SMALLEST, LARGEST = 0.01, 3.0
CALM = 0.99  # below this, what's left falls to a tenth within 230 steps


def calmest(bench, world, seed=0):
    """(the largest eigenvalue, weights) for each polymer, with the calmest weights that were found."""
    random = np.random.default_rng(seed)
    found = [_calmest(bench, place, world, random) for place in range(len(bench))]
    return np.array([one for one, _ in found]), np.array([weights for _, weights in found])


def _calmest(bench, place, world, random):
    wires, plain, size = bench.wires[place], bench.weights[place], bench.neurons[place]

    def largest(some):
        together = np.array([joined(np.where(wires, one, plain), size, world)[0] for one in some])
        return np.abs(np.linalg.eigvals(together)).max(axis=1)

    shape = (DRAWS, *wires.shape)
    some = np.exp(random.uniform(np.log(SMALLEST), np.log(LARGEST), shape)) * random.choice([-1, 1], shape)
    found = largest(some)
    for round_ in range(ROUNDS):  # the changes get smaller and smaller
        best = np.argsort(found)[:KEPT]
        by = 0.5 * 0.05 ** (round_ / ROUNDS)
        near = np.repeat(some[best], TRIES, axis=0)
        near = near * np.exp(random.uniform(-by, by, near.shape))
        some, found = np.concatenate([some[best], near]), np.concatenate([found[best], largest(near)])
    return found.min(), np.where(wires, some[found.argmin()], plain)
