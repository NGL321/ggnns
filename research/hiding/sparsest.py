"""Turn a network until it has as few and as simple wires as possible."""

import numpy as np

STARTS, SWEEPS, ANGLES, ZOOMS = 24, 40, 48, 4


def sparsest(turned, draw):
    """The matrix in the best coordinates. Its first neuron is the readout, which is known, so that one stays."""
    best = min((_from(turned, start) for start in _starts(turned.readout, draw)), key=_total)
    return best


def _starts(readout, draw):
    """Coordinates that begin with the readout, and go on at random."""
    for _ in range(STARTS):
        some = np.column_stack([readout, draw.standard_normal((len(readout), len(readout) - 1))])
        axes, sizes = np.linalg.qr(some)
        yield axes * np.sign(np.diag(sizes))


def _from(turned, axes):
    """Turn two axes at a time, each time by the best angle, until nothing gets better."""
    neurons = len(axes)
    wires = axes.T @ turned.wires @ _with_outside(axes)
    for _ in range(SWEEPS if neurons > 2 else 0):
        before = _total(wires)
        for one in range(1, neurons):
            for other in range(one + 1, neurons):
                wires = _best_angle(wires, one, other)
        if _total(wires) > before - 1e-9:
            break
    return wires


def _best_angle(wires, one, other):
    """A quarter turn only swaps two axes, so looking at a quarter is enough. Then zoom in."""
    middle, width = np.pi / 4, np.pi / 4
    for _ in range(ZOOMS):
        angles = middle + width * np.linspace(-1, 1, ANGLES)
        turns = _turns(angles, one, other, len(wires))
        turned = turns.transpose(0, 2, 1) @ wires @ _with_outside(turns)
        best = np.abs(turned).sum(axis=(1, 2)).argmin()
        middle, width = angles[best], width * 2 / ANGLES
    return turned[best] if _total(turned[best]) < _total(wires) else wires


def _turns(angles, one, other, neurons):
    turns = np.tile(np.eye(neurons), (len(angles), 1, 1))
    turns[:, one, one] = turns[:, other, other] = np.cos(angles)
    turns[:, one, other], turns[:, other, one] = -np.sin(angles), np.sin(angles)
    return turns


def _with_outside(axes):
    """Only the columns of the neurons turn. A, B and the push stay what they are."""
    neurons = axes.shape[-1]
    wide = np.zeros((*axes.shape[:-2], neurons + 3, neurons + 3))
    wide[..., :neurons, :neurons] = axes
    wide[..., range(neurons, neurons + 3), range(neurons, neurons + 3)] = 1
    return wide


def _total(wires):
    return np.abs(wires).sum()
