"""How much of a weight matrix a tenth of its numbers can hold, after different transforms."""

import numpy as np

from research.wavelets.tree import tree

BUDGET = 0.1
PARTS = (0, 0.02, 0.05, 0.1, 0.2, 0.4, 0.7, 1)  # of a whole tree


def share_of_largest(matrix, numbers):
    energy = np.sort(np.ravel(matrix) ** 2)[::-1]
    return float(energy[: max(0, int(numbers))].sum() / energy.sum())


def as_it_is(matrix, budget=BUDGET):
    return share_of_largest(matrix, budget * matrix.size)


def with_trees(matrix, random=None):
    """A tree for the rows and one for the columns. Each of their steps costs one number, for the pair that it takes."""
    left, right = tree(matrix, random), tree(matrix.T, random)
    return share_of_largest(left @ matrix @ right.T, BUDGET * matrix.size - sum(matrix.shape))


def with_best_trees(matrix, budget=BUDGET, **kind):
    """(the best share if both trees may stop early, how many steps they take then). `kind` goes to `tree`.

    An angle of its own costs one more number for each step.
    """
    price = 2 if kind.get("any_angle") else 1
    stops = [tuple(sorted({round(part * (size - 1)) for part in PARTS})) for size in matrix.shape]
    left, right = tree(matrix, stops=stops[0], **kind), tree(matrix.T, stops=stops[1], **kind)
    best = 0.0, 0
    for rows, one in zip(stops[0], left):
        half = one @ matrix
        for columns, other in zip(stops[1], right):
            share = share_of_largest(half @ other.T, budget * matrix.size - price * (rows + columns))
            best = max(best, (share, rows + columns))
    return best


def with_singular_vectors(matrix):
    """As many pairs of singular vectors as the budget allows."""
    pairs = int(BUDGET * matrix.size / sum(matrix.shape))
    energy = np.linalg.svd(matrix, compute_uv=False) ** 2
    return float(energy[:pairs].sum() / energy.sum())


def shuffled(matrix, random):
    return random.permutation(np.ravel(matrix)).reshape(matrix.shape)


def compare(matrix, seed=0):
    """Shares of the energy that a tenth of the numbers can hold."""
    other = shuffled(matrix, np.random.default_rng(seed))
    plain, plain_shuffled = as_it_is(matrix), as_it_is(other)
    best, steps = with_best_trees(matrix)
    return {
        "as it is": plain,
        "best wavelet trees": best,
        "steps in those trees": steps,
        "gain": best - plain,
        "gain, weights shuffled": with_best_trees(other)[0] - plain_shuffled,
        "gain from pairs only": with_best_trees(matrix, levels=1)[0] - plain,
        "gain with any angle": with_best_trees(matrix, any_angle=True)[0] - plain,
        "whole trees": with_trees(matrix),
        "whole trees, weights shuffled": with_trees(other),
        "singular vectors": with_singular_vectors(matrix),
    }
