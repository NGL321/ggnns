"""How well films tell the family, compared with one matrix: `python -m research.switching.guess_family`.

This goes back to experiment 2, so it uses its families, but tested with switches that are on or off.
"""

import numpy as np

from research.given import all_polymers
from research.switching.film import films, frame, wires_between_neurons
from research.switching.growth import multiplied

from behaviors import find_behaviors  # isort: skip
from families import family  # isort: skip
from fingerprints import fingerprints  # isort: skip
from guess import share_guessed  # isort: skip


def new_polymers(as_weight=False):
    """[(polymer, family)] for the polymers of three monomers with a switch that do something no earlier one does."""
    polymers = all_polymers()
    known, result = set(), []
    written, behaviors = fingerprints(polymers, not as_weight), find_behaviors(polymers, not as_weight)
    for polymer, mark, some in zip(polymers, written, behaviors):
        if mark is not None and mark not in known and len(polymer.kinds) == 3 and "switch" in polymer.kinds:
            result.append((polymer, family(some)))
        known.add(mark)
    return result


def labels(polymers, as_weight=False):
    """For every polymer: the eigenvalues of its one matrix, of all frames, and of whole periods, for all held signals."""
    wires = [wires_between_neurons(polymer, as_weight) for polymer in polymers]
    found = [films(polymers, setting, as_weight) for setting in range(4)]
    one, frames, periods = [], [], []
    for place, matrix in enumerate(wires):
        one.append(_eigenvalues(matrix, 2))
        each, whole = [], []
        for film in found:
            some = [frame(matrix, shut) for shut in film.shut[place, : film.period[place]]]
            values = [_eigenvalues(single, 2) for single in some]
            each.append(min((tuple(values[at:] + values[:at]) for at in range(len(values))), default=None))
            whole.append((len(some), _eigenvalues(multiplied(some), 1) if 0 < len(some) < 20 else None))
        frames.append(tuple(each))
        periods.append(tuple(whole))
    return one, frames, periods


def _eigenvalues(matrix, digits):
    values = np.linalg.eigvals(np.asarray(matrix, float))
    if np.abs(values).max(initial=0) > 1e6:
        return "large"
    return tuple(sorted((round(value.real, digits) + 0.0, round(value.imag, digits) + 0.0) for value in values))


def shares(as_weight=False):
    pairs = new_polymers(as_weight)
    families = [name for _, name in pairs]
    one, frames, periods = labels([polymer for polymer, _ in pairs], as_weight)
    most = max(families.count(name) for name in set(families)) / len(families)
    return {
        "polymers": len(pairs),
        "always the largest family": most,
        "one matrix": share_guessed(one, families),
        "every frame": share_guessed(frames, families),
        "whole periods": share_guessed(periods, families),
    }


if __name__ == "__main__":
    for as_weight in (False, True):
        print(
            "a control of -20" if as_weight else "on or off",
            {name: round(one, 3) for name, one in shares(as_weight).items()},
        )
