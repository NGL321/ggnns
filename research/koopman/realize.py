"""The smallest linear system with the same readout as a polymer, written out.

Its numbers are measurements: what the readout would be if a certain word came next. They change linearly,
with one matrix for each setting of the signals. All of it is exact.
"""

from dataclasses import dataclass
from fractions import Fraction

from research.koopman.settings import words
from research.koopman.whole_numbers import Runner


@dataclass(frozen=True)
class Linear:
    """measurements   the words; () is the readout itself
    start          their values before anything was heard
    matrices       one for each setting: values after = matrix x values before
    readout        how to read the readout off the values
    """

    measurements: list
    start: list
    matrices: list
    readout: list


def realize(polymer, longest=4):
    """None if words of this length don't fix it."""
    run = Runner(polymer)
    states = _states(run, longest)
    pasts, futures = _basis(run, states, words(longest))
    if not futures:
        return Linear([], [], [[] for _ in range(4)], [])
    table = [[Fraction(run.readout(state, word)) for word in futures] for state in pasts]
    inverse = _invert(table)
    matrices = []
    for setting in range(4):
        later = [[Fraction(run.readout(state, (setting, *word))) for word in futures] for state in pasts]
        change = _times(inverse, later)  # values after = values before x change, for rows of values
        matrices.append([list(column) for column in zip(*change)])
    now = _times(inverse, [[Fraction(state[0])] for state in pasts])
    return Linear(futures, [run.readout(run.start, word) for word in futures], matrices, [row[0] for row in now])


def _states(run, longest):
    seen, layer = {run.start: None}, [run.start]
    for _ in range(longest):
        layer = [after for state in layer for setting in range(4) if (after := run.step(state, setting)) not in seen]
        layer = list(dict.fromkeys(layer))
        seen.update(dict.fromkeys(layer))
    return list(seen)


def _basis(run, states, tests):
    """Pasts and futures, the shortest that will do, for which the table of readouts can be inverted."""
    rows = [[Fraction(run.readout(state, word)) for word in tests] for state in states]
    futures = _independent([list(column) for column in zip(*rows)])
    pasts = _independent([[row[place] for place in futures] for row in rows])
    return [states[place] for place in pasts], [tests[place] for place in futures]


def _independent(vectors):
    """The numbers of the vectors that aren't a combination of earlier ones."""
    kept, reduced = [], []
    for number, vector in enumerate(vectors):
        vector = list(vector)
        for pivot, row in reduced:
            if vector[pivot]:
                factor = vector[pivot]
                vector = [one - factor * other for one, other in zip(vector, row)]
        pivot = next((place for place, value in enumerate(vector) if value), None)
        if pivot is not None:
            kept.append(number)
            reduced.append((pivot, [value / vector[pivot] for value in vector]))
    return kept


def _times(one, other):
    columns = list(zip(*other))
    return [[sum(a * b for a, b in zip(row, column)) for column in columns] for row in one]


def _invert(matrix):
    size = len(matrix)
    rows = [list(row) + [Fraction(int(i == j)) for j in range(size)] for i, row in enumerate(matrix)]
    for column in range(size):
        pivot = next(row for row in range(column, size) if rows[row][column])
        rows[column], rows[pivot] = rows[pivot], rows[column]
        rows[column] = [value / rows[column][column] for value in rows[column]]
        for row in range(size):
            if row != column and rows[row][column]:
                factor = rows[row][column]
                rows[row] = [one - factor * other for one, other in zip(rows[row], rows[column])]
    return [row[size:] for row in rows]
