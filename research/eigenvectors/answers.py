"""Which eigenvectors a signal wakes up, and which of them can be seen at the readout."""

from collections import defaultdict

from basis import basis
from find_eigenvectors import find_eigenvectors
from graph import graph
from laplacian import laplacian
from null_space import TINY


def answers(polymer):
    """{signal: {what one step multiplies by: how often}} for signals that are held.

    An eigenvector counts if the signal wakes it up and the readout takes part in it. "How often" is 1 if
    its share of the answer only follows its eigenvalue, 2 if it also grows like the time, 3 like the time
    squared, and so on.
    """
    names, matrix, signals = graph(polymer)
    found = find_eigenvectors(laplacian(matrix, signals, "once"), signals)
    vectors, listens = basis(found)
    result = {}
    for place, signal in enumerate(names[:signals]):
        shares, start = defaultdict(float), 0
        for one in found:
            size = 1 + len(one.before)
            for seen in range(size):
                for woken in range(seen, size):
                    shares[one.step, woken - seen] += vectors[signals, start + seen] * listens[start + woken, place]
            start += size
        orders = defaultdict(int)
        for (step, late), share in shares.items():
            if abs(share) > TINY:
                orders[step] = max(orders[step], late + 1)
        result[signal] = dict(orders)
    return result
