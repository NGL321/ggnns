"""Replace a polymer without a switch by small loops side by side, one for each eigenvalue."""

from math import comb

import numpy as np

from research.wavelets.filters import linear_parts, tap_responses

STEPS = 48


def eigenvalues_with_depth(matrix):
    """{eigenvalue: how long a chain of loops it needs}. Repeated eigenvalues need chains, and 0 is a chain of relays."""
    values = np.linalg.eigvals(matrix)
    groups = []
    for value in values:
        for group in groups:
            if abs(np.mean(group) - value) < 0.05:
                group.append(value)
                break
        else:
            groups.append([value])
    return {complex(np.round(np.mean(group), 12)): len(group) for group in groups}


def loop_responses(matrix, steps=STEPS):
    """[loop in a chain, step]: what each small loop turns a tap into."""
    rows, names = [], []
    for value, depth in eigenvalues_with_depth(matrix).items():
        for place in range(depth):
            if abs(value) < 1e-6:
                rows.append([float(step == place) for step in range(steps)])
            else:
                rows.append(
                    [comb(step, place) * value ** (step - place) if step >= place else 0 for step in range(steps)]
                )
            names.append((value, place))
    return np.array(rows, complex), names


def compose(polymer):
    """(what goes into and comes out of each loop, multiplied, for every signal; largest error over all taps)."""
    inner, _ = linear_parts(polymer)
    said = tap_responses(polymer, STEPS)
    loops, names = loop_responses(inner)
    scale = np.maximum(1, np.abs(loops).max(axis=0))
    amounts, *_ = np.linalg.lstsq((loops / scale).T, (said / scale).T, rcond=1e-12)
    error = np.abs((amounts.T @ loops - said) / scale).max()
    used = [name for name, some in zip(names, np.abs(amounts).max(axis=1)) if some > 1e-7]
    return used, float(error)
