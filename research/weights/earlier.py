"""The main statements of the earlier explorations, tried again with random weights."""

import numpy as np

from research.compiled import compiled, pointer
from research.weights.dials import dial_wires
from research.weights.weighted import FAST, NEURONS, drawn

SMALL = 1e-9


def holes(bench):
    """For each polymer: how many independent circles its wires make if A, B and the push are one place, and directions don't
    matter. Controls and the inside of keepers and turners don't count. None if there's a part that no signal can reach."""
    result = []
    for place in range(len(bench)):
        if dial_wires(bench, place) is None:
            result.append(None)
            continue
        size, wires, inside = bench.neurons[place], bench.wires[place], bench.inside[place]
        parent = list(range(size + 1))

        def top(node, parent=parent):
            while parent[node] != node:
                node = parent[node]
            return node

        for listener, source in np.argwhere(inside):
            if listener != source:
                parent[top(listener)] = top(source)  # the two sides of a turner are one thing
        apart = len({top(node) for node in range(size + 1)})
        count = 0
        for listener, source in np.argwhere(wires):
            one, other = top(listener), top(min(source, size))
            count += 1
            if one != other:
                parent[one] = other
        pieces = len({top(node) for node in range(size + 1)})
        result.append(count - apart + pieces)
    return result


def told_by_eigenvalues(bench):
    """For polymers without a switch: what a tap leaves, read from the largest eigenvalue that A or B can reach and that the
    readout hears."""
    names = []
    for place in range(len(bench)):
        size = bench.neurons[place]
        largest = np.abs(
            _visible(bench.weights[place, :size, :size], bench.weights[place, :size, NEURONS : NEURONS + 2])
        ).max(initial=0)
        name = "keeps or grows" if abs(largest - 1) < 1e-6 else "fades" if largest < 1 else "explodes"
        names.append("gone" if largest < 1e-3 else name)
    return np.array(names)


def _visible(matrix, signals):
    """Eigenvalues of the smallest system that answers a tap in the same way (Ho and Kalman). The others don't show."""
    size = len(matrix)
    answers = [signals[0]]
    power = np.eye(size)[0]
    for _ in range(2 * size):
        power = power @ matrix
        answers.append(power @ signals)
    table = np.block([[answers[i + j][None] for j in range(size)] for i in range(size)])
    later = np.block([[answers[i + j + 1][None] for j in range(size)] for i in range(size)])
    left, strengths, right = np.linalg.svd(table)
    kept = strengths > 1e-9 * max(1, strengths[0])
    root = np.sqrt(strengths[kept])
    return np.linalg.eigvals((left[:, : len(root)] / root).T @ later @ (right[: len(root)].T / root))


def pump(bench):
    """(the most that any set of shut switches grows per step, the most that any order of them does)"""
    single, any_order = np.zeros(len(bench)), np.zeros(len(bench))
    compiled(FAST / "pump.c").pump_all(*bench.packed(), pointer(single), pointer(any_order))
    return single, any_order


def still_rounds_to_the_same(bench, spread, random, steps=2000, most=3):
    """Of the polymers whose readout stays within `most` for a long random word: where the readout still rounds to the same
    whole number at every step once the weights are off."""
    signals = _word(random, steps)
    exact, off = bench.run(*signals), drawn(bench, spread, random).run(*signals)
    small = np.abs(exact).max(axis=1) <= most
    return small, (np.round(off) == exact).all(axis=1)


def leftover(bench, places, spread, random, steps=300):
    """For change detectors: how large the answer still is after a long time with the signal on, as a share of its peak."""
    off, on = np.zeros(steps), (np.arange(steps) >= 20) * 1.0
    some = drawn(bench.some(places), spread, random)
    shares = []
    for one, other in ((on, off), (off, on)):
        answer = np.abs(some.run(one, other) - some.run(off, off))
        peak = answer.max(axis=1)
        shares.append(np.where(peak > SMALL, answer[:, -24:].max(axis=1) / np.maximum(peak, SMALL), 0))
    return np.maximum(*shares)


def remembers(bench, random, different=300, shared=600, watched=60, enough=0.01):
    """Where two different pasts still make a difference after the same `shared` steps: more than 1% of what the readout does.
    A polymer that forgets like this can be described as closely as one likes by its last few inputs (Boyd and Chua)."""
    steps = different + shared
    one, other = (_word(random, steps) for _ in range(2))
    other[:, different:] = one[:, different:]
    first, second = bench.run(*one), bench.run(*other)
    apart = np.abs(first - second)[:, -watched:].max(axis=1)
    usual = np.maximum(np.abs(first), np.abs(second))[:, -4 * watched :].max(axis=1)
    return apart > enough * np.maximum(usual, SMALL)


def is_a_latch(bench, held=97, last=1200):
    """Where the same setting, held for a long time, can lead to rest at two different values, depending on which two settings
    came before. Such a polymer still knows something about them, without counting anything."""
    found = np.zeros(len(bench), bool)
    for setting in range(4):
        low, high = np.full(len(bench), np.inf), np.full(len(bench), -np.inf)
        for before in range(16):
            order = np.repeat([before // 4, before % 4, setting], [held, held, last])
            end = bench.run(order & 1, order >> 1)[:, -60:]
            rests = (np.ptp(end, axis=1) < SMALL) & (np.abs(end[:, -1]) < 1e6)  # beyond that, it ran away
            low[rests] = np.minimum(low, end[:, -1])[rests]
            high[rests] = np.maximum(high, end[:, -1])[rests]
        found |= high - low > 1e-3
    return found


def _word(random, steps):
    """A and B stay on or off for one to five steps at a time."""
    return np.repeat((random.random((2, steps)) < 0.5).astype(float), random.integers(1, 6, steps), axis=1)[:, :steps]


def agree(told, found):
    """How often the eigenvalues tell the same as the test with a tap."""
    same = (
        (told == found)
        | ((told == "keeps or grows") & np.isin(found, ("keeps", "grows")))
        | ((told == "fades") & (found == "gone"))
    )
    return same.mean()
