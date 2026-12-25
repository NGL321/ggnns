"""Rules about eigenvalues, checked on every polymer of up to three monomers: `python check_rules.py`."""

import numpy as np
from characteristic import characteristic
from graph import graph
from laplacian import laplacian
from loops import loop_signs, only_loops
from polymers import census, family
from read_family import read_family
from roots import roots
from swings import only_while_held, swings

TINY = 1e-6


def steps(polymer):
    """What one step multiplies each pattern of the neurons by."""
    _, matrix, signals = graph(polymer)
    return np.array([root for root, _ in roots(characteristic(matrix[signals:, signals:]))])


def only_loops_matter(polymer):
    _, matrix, _ = graph(polymer)
    return characteristic(matrix) == characteristic(only_loops(matrix))


def nothing_fades(polymer):
    """If nothing grows, each pattern is gone after a few steps or lasts forever."""
    sizes = np.abs(steps(polymer))
    return sizes.max() > 1 + TINY or bool(np.all((sizes < TINY) | (np.abs(sizes - 1) < TINY)))


def in_degree_misses_keepers(polymer):
    _, matrix, signals = graph(polymer)
    as_relays = matrix - np.diag(np.maximum(np.diag(matrix), 0))
    return np.array_equal(laplacian(matrix, signals, "in"), laplacian(as_relays, signals, "in"))


def degrees_calm_it_down(polymer):
    """Counted by in- or out-degree, no pattern grows."""
    _, matrix, signals = graph(polymer)
    values = [np.linalg.eigvals(laplacian(matrix, signals, count)) for count in ("in", "out")]
    return min(np.real(some).min() for some in values) > -TINY


def pushes_on(polymer):
    return loop_signs(graph(polymer)[1])[0]


def off_the_axis(polymer):
    """Is one of them negative or complex?"""
    return any(abs(step.imag) > TINY or step.real < -TINY for step in steps(polymer))


def check(rows):
    """[(rule, how often it holds, how many polymers it is about)] for a list of (polymer, behaviors)."""
    polymers = [polymer for polymer, _ in rows]
    plain = [(polymer, family(behaviors)) for polymer, behaviors in rows if "switch" not in polymer.kinds]
    rhythm = np.any(list((found := swings(polymers)).values()), axis=0)
    held = only_while_held(found)

    def among(rule, some):
        some = list(some)
        return sum(map(rule, some)), len(some)

    def having(behavior):
        return [polymer for polymer, behaviors in rows if behavior in behaviors]

    swinging = [polymer for polymer, one in zip(polymers, rhythm) if one]
    return [
        ("The eigenvalues only depend on wires that lie on loops", *among(only_loops_matter, polymers)),
        ("With weights of 1 and -1, nothing fades slowly", *among(nothing_fades, polymers)),
        ("The in-degree Laplacian stays the same if keepers become relays",
         *among(in_degree_misses_keepers, [one for one in polymers if "keeper" in one.kinds])),
        ("Counted by in- or out-degree, nothing grows", *among(degrees_calm_it_down, polymers)),
        ("What holds has a loop that pushes on", *among(pushes_on, having("level"))),
        ("What chooses has a loop that pushes on", *among(pushes_on, having("chooses"))),
        ("What swings has a negative or complex eigenvalue, without a switch",
         *among(off_the_axis, [one for one in swinging if "switch" not in one.kinds])),
        ("What swings has a negative or complex eigenvalue, with a switch",
         *among(off_the_axis, [one for one in swinging if "switch" in one.kinds])),
        ("What swings only while a signal is held has one too",
         *among(off_the_axis, [polymer for polymer, one in zip(polymers, held) if one])),
        ("The eigenvectors give the same family as the tests, without a switch",
         sum(read_family(polymer) == name for polymer, name in plain), len(plain)),
    ]  # fmt: skip


if __name__ == "__main__":
    everything = [(polymer, behaviors) for rows in census(3).values() for polymer, behaviors, _ in rows]
    for rule, holds, number in check(everything):
        print(f"{holds:6} of {number:6}  {rule}")
