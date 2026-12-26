"""A polymer as a few switches with straight wires between them.

A row says how much of each source comes in, and how late: {source: fraction}. Sources are the signals "A" and "B", a
single pulse at the "start" which stands for the steady push, and the switches 0, 1, 2.
"""

from dataclasses import dataclass

from research.categories.rational import DELAY, ONE, SINCE_THE_START, ZERO, add, loop, multiply, scale
from research.given import STRONG, weights

START = "start"


@dataclass(frozen=True)
class Gate:
    """It lets its signal through while that's above 0 and no control is.

    signal    a row
    controls  a set of rows, each as sorted pairs
    """

    signal: tuple
    controls: frozenset


@dataclass(frozen=True)
class Net:
    """readout  a row
    gates    {number: Gate}
    """

    readout: tuple
    gates: dict


def packed(row):
    """A row as sorted pairs, so that it can be compared."""
    return tuple(
        sorted(
            ((source, value) for source, value in row.items() if value != ZERO),
            key=lambda pair: (isinstance(pair[0], int), pair[0]),
        )
    )


def add_rows(one, other, factor=ONE):
    """one + factor * other"""
    result = dict(one)
    for source, value in dict(other).items():
        result[source] = add(result.get(source, ZERO), multiply(factor, value))
    return {source: value for source, value in result.items() if value != ZERO}


def net_of(polymer):
    """All relays, mixers, keepers and turners are worked out. What's left are switches, and what goes from one to another."""
    matrix, switches = weights(polymer)
    size = len(switches)
    names = [*range(size), "A", "B", START]
    heard, controls = {}, {}
    for listener in range(size):
        row, held = {}, {}
        for place, weight in enumerate(matrix[listener]):
            if not weight:
                continue
            gain = SINCE_THE_START if names[place] == START else ONE
            if switches[listener] and weight == -STRONG:
                held[names[place]] = gain
            else:
                row[names[place]] = scale(gain, int(weight))
        heard[listener], controls[listener] = row, held
    lines = {
        neuron: {source: multiply(DELAY, value) for source, value in heard[neuron].items()}
        for neuron in range(size)
        if not switches[neuron]
    }
    solved = _solve(lines)
    gates = {
        neuron: Gate(
            packed(_through(solved, heard[neuron], switches)),
            frozenset({packed(_through(solved, controls[neuron], switches))} - {()}),
        )
        for neuron in range(size)
        if switches[neuron]
    }
    return Net(packed(_through(solved, {0: ONE}, switches)), gates)


def _solve(lines):
    """Each neuron that isn't a switch in terms of signals and switches."""
    left = dict(lines)
    done = {}
    for neuron in list(left):
        row = left.pop(neuron)
        back = row.pop(neuron, ZERO)
        if back != ZERO:
            row = {source: multiply(loop(back), value) for source, value in row.items()}
        for others in (left, done):
            for other, line in others.items():
                if neuron in line:
                    factor = line.pop(neuron)
                    others[other] = add_rows(line, row, factor)
        done[neuron] = row
    return done


def _through(solved, row, switches):
    """The row with every neuron replaced by what it hears. A switch speaks one step after it hears."""
    result = {}
    for source, value in row.items():
        if source in solved:
            result = add_rows(result, solved[source], value)
        elif isinstance(source, int):
            result = add_rows(result, {source: ONE}, value)
        else:
            result = add_rows(result, {source: value})
    return {source: multiply(DELAY, value) if isinstance(source, int) else value for source, value in result.items()}
