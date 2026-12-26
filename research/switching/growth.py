"""What a film does to a nudge: erase it, keep it, or make it grow."""

import numpy as np

ERASES, KEEPS, GROWS = "erases", "keeps", "grows"


def multiplied(frames):
    """All frames one after the other, in whole numbers: the first one is applied first."""
    result = np.eye(len(frames[0]), dtype=object)
    for one in frames:
        result = one.astype(object) @ result
    return result


def largest_eigenvalue(matrix):
    """Its absolute value. For whole-number matrices it's exactly 0 or at least 1, so small errors are cut off."""
    top = max((abs(int(value)) for value in np.ravel(matrix)), default=0)
    if not top:
        return 0.0
    size = float(np.abs(np.linalg.eigvals(np.asarray(matrix / top, float))).max()) * top
    return 0.0 if size < 0.5 else max(1.0, size)


def verdict(growth):
    """Between 1 and 1.02 is an error of rounding: no whole-number matrix of up to six neurons has a value there."""
    return ERASES if growth == 0 else KEEPS if growth < 1.02 else GROWS


def growth_per_step(frames):
    """The whole film as one number: by how much its slowest-fading pattern grows with every step."""
    return largest_eigenvalue(multiplied(frames)) ** (1 / len(frames))


def steps_until_gone(frames):
    """After how many steps every nudge is gone, whenever it came. None if some stay."""
    longest = 0
    for start in range(len(frames)):
        product, steps = np.eye(len(frames[0]), dtype=object), 0
        while product.any():
            if steps > len(frames) * len(frames[0]):
                return None
            product = frames[(start + steps) % len(frames)].astype(object) @ product
            steps += 1
        longest = max(longest, steps)
    return longest
