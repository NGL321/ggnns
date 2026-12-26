"""Tell whether two polymers do the same thing."""

import numpy as np
from run import Bench

WARM_UP = 40  # lets a polymer with a steady push settle before the signals start
LATEST = 24  # a response may start this many steps late
COMPARED = 60


def fingerprints(polymers, strict=False):
    """Equal for polymers that turn the same signals into the same output.

    It doesn't matter how late the output comes, whether it is upside down, or which signal is
    called A. None for polymers that don't respond. `strict`: see Bench.
    """
    bench = Bench(polymers, strict)
    signals = np.concatenate([np.zeros((WARM_UP, 2)), _test_signals()])
    responses = [_response(bench, signals[:, 0], signals[:, 1]), _response(bench, signals[:, 1], signals[:, 0])]
    found = []
    for pair in zip(*responses):
        written = [text for text in map(_write, pair) if text]
        found.append(min(written) if written else None)
    return found


def _test_signals():
    """Random taps first, then long blocks of A, of both, of B, and of nothing.

    The taps are whole numbers of 1/64. All weights are whole numbers, so nothing gets rounded, and
    two polymers that do the same thing give exactly the same numbers.
    """
    random = np.random.default_rng(5)
    taps = random.random((44, 2)) * (random.random((44, 2)) < 0.6)
    taps[:2], taps[2] = 0, (0.375, 0.625)
    taps = np.round(taps * 64) / 64
    blocks = [np.tile(both, (10, 1)) for both in ((1.0, 0.0), (1.0, 1.0), (0.0, 1.0), (0.0, 0.0))]
    return np.concatenate([taps, *blocks])


def _response(bench, a, b):
    return (bench.run(a, b) - bench.run(0 * a, 0 * b))[:, WARM_UP:]


def _write(response):
    heard = np.flatnonzero(np.abs(response) > 0)
    if len(heard) == 0:
        return None
    start = heard[0]
    if start > LATEST:
        return "late"
    return str((response[start:][:COMPARED] * np.sign(response[start]) + 0.0).tolist())
