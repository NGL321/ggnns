"""The main statements of the earlier explorations, tried again with random weights."""

import numpy as np

from research.compiled import compiled, pointer
from research.weights.lasting import lasting
from research.weights.weighted import FAST, NEURONS, drawn

SMALL = 1e-9


def holes(bench):
    """For each polymer: how many independent circles its wires make if A, B and the push are one place, and directions don't
    matter. Controls and the inside of keepers and turners don't count."""
    result = []
    for place in range(len(bench)):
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
    return np.array(result)


def told_by_eigenvalues(bench):
    """For polymers without a switch: what a tap leaves, read from the largest eigenvalue that A or B can reach and that the
    readout hears."""
    names = []
    for place in range(len(bench)):
        size = bench.neurons[place]
        matrix, signals = bench.weights[place, :size, :size], bench.weights[place, :size, NEURONS : NEURONS + 2]
        answer = [np.eye(size)[0]]
        for _ in range(200):  # what the readout hears of each neuron, so many steps later
            answer.append(answer[-1] @ matrix)
        said = np.abs(np.array(answer) @ signals).max(axis=1)
        visible = [abs(value) for value in np.linalg.eigvals(matrix) if _counts(value, matrix, signals)]
        largest = max(visible, default=0)
        gone = said[size:].max() < SMALL or largest < 1e-6
        names.append("gone" if gone else "keeps or grows" if abs(largest - 1) < 1e-7 else "fades" if largest < 1 else "explodes")
    return np.array(names)


def _counts(value, matrix, signals):
    """Whether signals can reach this eigenvalue's pattern, and the readout hears it (Popov, Belevitch and Hautus)."""
    size = len(matrix)
    shifted = matrix - value * np.eye(size)
    reached = np.linalg.matrix_rank(np.column_stack([shifted, signals]), 1e-9) == size
    heard = np.linalg.matrix_rank(np.vstack([shifted, np.eye(size)[:1]]), 1e-9) == size
    return reached and heard


def pump(bench):
    """(the most that any set of shut switches grows per step, the most that any order of them does)"""
    single, any_order = np.zeros(len(bench)), np.zeros(len(bench))
    compiled(FAST / "pump.c").pump_all(*bench.packed(), pointer(single), pointer(any_order))
    return single, any_order


def still_rounds_to_the_same(bench, spread, random, steps=2000, most=3):
    """Of the polymers whose readout stays within `most` for a long random word: where the readout still rounds to the same
    whole number at every step once the weights are off."""
    signals = np.repeat((random.random((2, steps)) < 0.5).astype(float), random.integers(1, 6, steps), axis=1)[:, :steps]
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


def agree(told, found):
    """How often the eigenvalues tell the same as the test with a tap."""
    same = (told == found) | ((told == "keeps or grows") & np.isin(found, ("keeps", "grows"))) | ((told == "fades") & (found == "gone"))
    return same.mean()


def tap(bench):
    return lasting(bench)
