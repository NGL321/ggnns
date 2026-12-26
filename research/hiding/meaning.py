"""What a straight part does: the echo of a single tap of A, of B and of the push."""

from collections import defaultdict

import numpy as np

from research.hiding.part import SOURCES

STEPS = 14  # more than enough to tell parts of up to 6 neurons apart


def echo(wires, readout):
    """steps × (A, B, push). It adds up all routes of 1, 2, 3, ... wires to the readout, in any coordinates."""
    between, tapped = wires[:, :-SOURCES], wires[:, -SOURCES:]
    heard = []
    for _ in range(STEPS):
        heard.append(readout @ tapped)
        tapped = between @ tapped
    return np.array(heard)


def as_key(heard):
    """With weights of 1 and -1, every echo is a whole number."""
    return tuple(np.rint(heard).astype(int).ravel())


def by_meaning(parts):
    """{echo: all parts that have it, the simplest first}"""
    groups = defaultdict(list)
    for part in parts:
        groups[as_key(echo(part.wires, np.eye(part.neurons)[0]))].append(part)
    return {key: sorted(group, key=_size) for key, group in groups.items()}


def _size(part):
    return part.neurons, np.count_nonzero(part.wires), len(part.name)
