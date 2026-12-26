"""Simple polymers as filters: what they turn a single tap into."""

import numpy as np

from research.given import weights


def linear_parts(polymer):
    """(wires between neurons, wires from A, B and the steady push) of a polymer without a switch."""
    matrix, switches = weights(polymer)
    assert not switches.any()
    return matrix[:, : len(switches)], matrix[:, len(switches) :]


def tap_responses(polymer, steps):
    """[signal, step]: what the readout says after a single tap of A, of B, and of the steady push."""
    inner, outer = linear_parts(polymer)
    states, said = outer, []
    for _ in range(steps):
        said.append(states[0])
        states = inner @ states
    return np.array(said).T


def has_a_loop(polymer):
    inner, _ = linear_parts(polymer)
    return np.linalg.matrix_power(inner, len(inner)).any()


def without_delay(response):
    """A filter as a tuple that starts with a positive number: when it starts and its sign don't matter."""
    some = np.flatnonzero(response)
    if not len(some):
        return ()
    cut = response[some[0] : some[-1] + 1].astype(int)
    return tuple((cut * np.sign(cut[0])).tolist())


def split_filters(polymers, steps=12):
    """{filter: first polymer} for all polymers without a loop in which only A reaches the readout."""
    found = {}
    for polymer in polymers:
        if "switch" in polymer.kinds or has_a_loop(polymer):
            continue
        a, b, push = tap_responses(polymer, steps)
        if a.any() and not b.any() and not push.any():
            found.setdefault(without_delay(a), polymer)
    return found


def keep_energy(one, other):
    """True if the two filters together never change how large a signal is, whatever its rhythm."""
    turns = np.exp(-2j * np.pi * np.arange(64) / 64)
    total = sum(np.abs(np.polyval(np.array(some, float), turns)) ** 2 for some in (one, other))
    return bool(np.ptp(total) < 1e-9)


def can_be_undone(one, other):
    """True if mixers and relays can rebuild the signal from both. That works unless both lose the same rhythm."""
    lost, also_lost = np.roots(one), np.roots(other)
    return not any(np.isclose(rhythm, also_lost).any() for rhythm in lost)
