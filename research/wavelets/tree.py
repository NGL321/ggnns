"""A wavelet tree for the rows of a matrix: two neurons at a time become their sum and their difference."""

import numpy as np

HALF = np.pi / 4


def tree(matrix, random=None, stops=(), levels=None, any_angle=False):
    """An orthogonal matrix that is a product of such steps. With `stops`, one after each of these numbers of steps.

    Sum and difference are the eigenvectors of two neurons that push each other equally. The two rows that leave the
    smallest difference go first. Differences are finished, and sums go on, until one is left. If two rows are nearly
    opposite, one of them is turned over.

    random     take any two rows instead
    levels     how often a neuron can be part of a sum. 1 only makes pairs, and more make it a tree
    any_angle  mix the two rows in the proportions that fit them best, instead of half and half
    """
    size = len(matrix)
    products, steps = (matrix @ matrix.T).astype(float), np.eye(size)
    depth, active, kept = np.zeros(size, int), np.ones(size, bool), {0: np.eye(size)}
    for step in range(1, size):
        if random:
            one, other = random.choice(np.flatnonzero(active), 2, replace=False)
        elif active.sum() > 1:
            one, other = _closest_pair(products, active, any_angle)
        else:
            kept.update({stop: steps.copy() for stop in stops if stop >= step})
            break
        turn = _best_angle(products, one, other) if any_angle else HALF * (1 if products[one, other] >= 0 else -1)
        for rows in (products, steps, products.T):
            first, second = rows[one].copy(), rows[other].copy()
            rows[one] = np.cos(turn) * first + np.sin(turn) * second
            rows[other] = np.sin(turn) * first - np.cos(turn) * second
        if any_angle and products[other, other] > products[one, one]:
            one, other = other, one
        active[other] = False
        depth[one] = max(depth[one], depth[other]) + 1
        if levels and depth[one] >= levels:
            active[one] = False
        if step in stops:
            kept[step] = steps.copy()
    return [kept[stop] for stop in stops] if stops else steps


def _closest_pair(products, active, any_angle):
    places = np.flatnonzero(active)
    some = products[np.ix_(places, places)]
    sizes = np.maximum(np.diag(some), 1e-30)
    alike = np.abs(some) / (np.sqrt(np.outer(sizes, sizes)) if any_angle else (sizes[:, None] + sizes[None]) / 2)
    np.fill_diagonal(alike, -1)
    one, other = np.unravel_index(np.argmax(alike), alike.shape)
    return places[one], places[other]


def _best_angle(products, one, other):
    """The one that leaves nothing in common between the two results."""
    return np.arctan2(2 * products[one, other], products[one, one] - products[other, other]) / 2
