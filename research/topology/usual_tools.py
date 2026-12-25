"""Path homology and directed cliques, the usual ways to find holes in a directed network."""

import numpy as np


def path_holes(points, arrows):
    """First path homology (Grigor'yan, Lin, Muranov and Yau). Short detours and two-way arrows are filled in."""
    arrows = [arrow for arrow in arrows if arrow[0] != arrow[1]]
    pairs = [(start, middle, end) for start, middle in arrows for other, end in arrows if other == middle]
    missing = sorted({(start, end) for start, _, end in pairs if start != end} - set(arrows), key=str)
    filled, leftover = _edges_of(pairs, arrows), np.zeros((len(missing), len(pairs)))
    for number, (start, _, end) in enumerate(pairs):
        if (start, end) in missing:
            leftover[missing.index((start, end)), number] = 1
    return _circles(points, arrows) - _rank(filled @ _solutions(leftover))


def clique_holes(points, arrows):
    """First homology of the directed clique complex. Only triangles with a direct arrow are filled in."""
    arrows = [arrow for arrow in arrows if arrow[0] != arrow[1]]
    triangles = [(a, b, c) for a, b in arrows for other, c in arrows if other == b and (a, c) in arrows]
    return _circles(points, arrows) - _rank(_edges_of(triangles, arrows))


def _circles(points, arrows):
    ends = np.zeros((len(points), len(arrows)))
    for number, (start, end) in enumerate(arrows):
        ends[points.index(end), number] += 1
        ends[points.index(start), number] -= 1
    return len(arrows) - _rank(ends)


def _edges_of(triples, arrows):
    result = np.zeros((len(arrows), len(triples)))
    for number, (start, middle, end) in enumerate(triples):
        result[arrows.index((start, middle)), number] += 1
        result[arrows.index((middle, end)), number] += 1
        if (start, end) in arrows:
            result[arrows.index((start, end)), number] -= 1
    return result


def _solutions(matrix):
    if not matrix.size:
        return np.eye(matrix.shape[1])
    _, sizes, rows = np.linalg.svd(matrix)
    return rows[int((sizes > 1e-9).sum()) :].T


def _rank(matrix):
    return int(np.linalg.matrix_rank(matrix)) if matrix.size else 0
