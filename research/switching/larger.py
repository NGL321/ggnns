"""Random polymers of more than three monomers: does switching alone ever make something grow?

`python -m research.switching.larger` takes a few minutes.
"""

from itertools import product

import numpy as np

KINDS = ("relay", "mixer", "switch", "keeper", "turner")
LONGEST = 9  # orders of up to so many frames
MOST = 3000  # products that are followed at each length


def random_polymer(random, monomers):
    """(wires between neurons, rows of the switches). A wire comes from outside in 15% of all cases, and adds nothing."""
    kinds = [KINDS[one] for one in random.integers(0, len(KINDS), monomers)]
    first = np.cumsum([0] + [2 if kind == "turner" else 1 for kind in kinds])
    wires = np.zeros((first[-1], first[-1]), int)
    for number, kind in enumerate(kinds):
        row = first[number]
        for _ in range(2 if kind == "mixer" else 1):
            if random.random() < 0.85:
                wires[row, random.integers(first[-1])] += random.choice((-1, 1)) if kind in ("mixer", "relay") else 1
        if kind == "keeper":
            wires[row, row] += 1
        if kind == "turner":
            wires[row, row + 1] -= 1
            wires[row + 1, row] = 1
    return wires, [int(first[number]) for number, kind in enumerate(kinds) if kind == "switch"]


def growth_by_switching(wires, switches):
    """None unless every frame is calm. Then by how much the best order of frames grows with each step, and 0 if none does."""
    frames = []
    for shut in product((0, 1), repeat=len(switches)):
        one = wires.copy()
        one[[row for row, closed in zip(switches, shut) if closed]] = 0
        frames.append(one)
    frames = np.array(frames)
    if _radius(frames).max() > 1.02:
        return None
    best, layer = 0.0, frames
    for length in range(2, LONGEST + 1):
        layer = np.unique(np.einsum("aij,bjk->abik", frames, layer).reshape(-1, *wires.shape), axis=0)[:MOST]
        growth = _radius(layer).max() ** (1 / length)
        if growth > 1.02:
            best = max(best, float(growth))
    return best


def _radius(matrices):
    return np.abs(np.linalg.eigvals(matrices.astype(float))).max(axis=-1)


def survey(monomers, tries, seed=1):
    """(polymers with one to three switches and only calm frames, [growth of those that some order makes grow])."""
    random = np.random.default_rng(seed)
    calm, growing = 0, []
    for _ in range(tries):
        wires, switches = random_polymer(random, monomers)
        if not 1 <= len(switches) <= 3:
            continue
        growth = growth_by_switching(wires, switches)
        calm += growth is not None
        if growth:
            growing.append(growth)
    return calm, growing


if __name__ == "__main__":
    for monomers, tries in ((3, 60000), (4, 120000), (5, 60000), (6, 20000)):
        calm, growing = survey(monomers, tries)
        print(
            f"{monomers} monomers: {calm} with only calm frames, {len(growing)} grow in some order",
            [round(one, 3) for one in growing],
            flush=True,
        )
