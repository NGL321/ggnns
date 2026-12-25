"""Look up weights by ID."""

import numpy as np


def find_weights(weight_ids, blueprint, flat):
    """The values of some weights, or None if they aren't known, and whether they are fixed.

    With a flat graph, every value is known. Without one, only fixed weights have a value.
    """
    if flat is not None:
        ids = np.asarray(weight_ids)
        return flat.weights[ids], bool(flat.fixed[ids].all())

    first = 0
    for block in blueprint.weights:
        if weight_ids[0] < first + block.count:
            break
        first += block.count
    if not block.fixed:
        return None, False
    return np.broadcast_to(np.ravel(block.values), block.count), True
