"""Check every statement of this experiment on all polymers: `python -m research.topology.check`."""

import random
from collections import Counter, defaultdict

import numpy as np

from research.given import OUTSIDE, all_polymers, weights, with_a_switch
from research.topology.drawing import draw
from research.topology.growth import growth
from research.topology.holes import count_holes, linked_loops, loops_around, only_concerns_the_push, only_hole
from research.topology.responses import answer, repeats
from research.topology.resting import pairs_of_signals, resting
from research.topology.run_drawing import run_drawing
from research.topology.shorten import shorten
from research.topology.standard_form import WIRE, standard_form
from research.topology.usual_tools import clique_holes, path_holes


def sort_into_types(polymers):
    """{standard form: its polymers}. Polymers whose readout nothing can reach are left out."""
    types = defaultdict(list)
    for polymer in polymers:
        drawing = shorten(polymer)
        if drawing is not None:
            types[standard_form(drawing)].append(polymer)
    return types


def has_switch(form):
    return form != WIRE and "switch" in form[0]


def shortening_changes_nothing(polymers, count=3000, steps=22):
    """How many of a sample say the same as their shortened drawing, exactly, for whole-number signals."""
    draws = random.Random(1)
    sample = draws.sample(polymers, count)
    same = 0
    for polymer in sample:
        signals = {name: [draws.randint(-3, 3) for _ in range(steps)] for name in "AB"}
        drawing = shorten(polymer)
        expected = [0] * steps if drawing is None else run_drawing(drawing, signals)
        same += expected[1:] == answer(polymer, signals)[:-1]
    return same, count


def single_holes(types):
    """{(what, delay, sign): (types, polymers)} for types without a switch and with one hole."""
    found = defaultdict(lambda: [0, 0])
    for form, polymers in types.items():
        if not has_switch(form) and count_holes(form) == 1:
            found[only_hole(form)][0] += 1
            found[only_hole(form)][1] += len(polymers)
    return {hole: tuple(numbers) for hole, numbers in sorted(found.items(), key=str)}


def single_holes_do_as_expected(types):
    """A loop repeats what it holds after its delay, with its sign. Two routes answer a tap twice, that far apart."""
    right = Counter()
    for form, polymers in types.items():
        if has_switch(form) or count_holes(form) != 1:
            continue
        what, delay, sign = only_hole(form)
        for polymer in polymers:
            right[what, "push only" if only_concerns_the_push(form) else repeats(polymer, what, delay, sign)] += 1
    return right


def linked_pairs(types):
    """{(loop, loop): (polymers, growth per step)} for two loops that share a neuron."""
    found = {}
    for form, polymers in types.items():
        if has_switch(form):
            continue
        for group, wires, loops in linked_loops(form):
            if loops == 2:
                pair = loops_around(group, wires)
                found[pair] = (found.get(pair, (0, 0))[0] + len(polymers), round(float(growth(group, wires)), 3))
    return dict(sorted(found.items()))


def apart_or_linked(types):
    """{(sizes of the groups of linked loops), "gone" / "stays" / "runs away": polymers}"""
    found = Counter()
    for form, polymers in types.items():
        if not has_switch(form):
            groups = linked_loops(form)
            most = max((growth(group, wires) for group, wires, _ in groups), default=0)
            ends = "gone" if most < 1e-9 else "stays" if most < 1.0001 else "runs away"
            found[tuple(sorted((loops for *_, loops in groups), reverse=True)), ends] += len(polymers)
    return found


def resting_states(polymers):
    """{(numbers of resting states that occur, whether something can slide, a loop that pushes on): polymers}"""
    pairs, found = pairs_of_signals(), Counter()
    for polymer in polymers:
        rest = resting(polymer, pairs)
        found[tuple(sorted(set(rest.number.tolist()))), rest.flat, _pushes_on(polymer)] += 1
    return found


def constant_values(polymers):
    """{how many independent values it can hold without changing: polymers}, for those without a switch.

    That's the size of H0. The size of H1, the steady pushes it can't absorb, is always the same.
    """
    found = Counter()
    for polymer in polymers:
        matrix, switches = weights(polymer)
        if not switches.any():
            neurons = len(switches)
            found[neurons - int(np.linalg.matrix_rank(np.eye(neurons) - matrix[:, :neurons]))] += 1
    return found


def _pushes_on(polymer):
    """Whether some loop flips the sign an even number of times."""
    drawing = draw(polymer)
    points = list(drawing.points)
    wires = [
        (points.index(source), points.index(listener), role, tuple(delays.items()))
        for (source, listener, role), delays in drawing.wires.items()
        if source not in OUTSIDE
    ]
    return any(sign > 0 for _, sign in loops_around(range(len(points)), wires))


def what_usual_tools_see(polymers):
    """{(loop or not, seen by path homology, seen by directed cliques): polymers with a hole}"""
    found = Counter()
    for polymer in polymers:
        drawing = draw(polymer)
        points = [*drawing.points, *drawing.signals]
        arrows = sorted({(source, listener) for source, listener, _ in drawing.wires}, key=str)
        if sum(map(len, drawing.wires.values())) - len(points) + 1:
            inner = [(points.index(source), points.index(listener), "", ()) for source, listener in arrows]
            loop = any(_returns(start, inner) for start in range(len(points)))
            found[loop, path_holes(points, arrows) > 0, clique_holes(points, arrows) > 0] += 1
    return found


def _returns(start, wires):
    found, waiting = set(), [start]
    while waiting:
        point = waiting.pop()
        for source, listener, *_ in wires:
            if source == point and listener not in found:
                found.add(listener)
                waiting.append(listener)
    return start in found


def report():
    polymers = all_polymers()
    types = sort_into_types(polymers)
    plain = {form: some for form, some in types.items() if not has_switch(form)}
    same, tried = shortening_changes_nothing(polymers)
    print(f"same readout as the shortened drawing: {same} of {tried}")
    print(
        "polymers", len(polymers), "of which nothing reaches the readout", len(polymers) - sum(map(len, types.values()))
    )
    print("types", len(types), "without a switch", len(plain), "from", sum(map(len, plain.values())), "polymers")
    for name, some in (("without a switch", plain), ("with one", {f: p for f, p in types.items() if has_switch(f)})):
        print(name, "by holes, types:", sorted(Counter(map(count_holes, some)).items()))
    print("single holes:", *single_holes(types).items(), sep="\n  ")
    print("do as expected:", dict(single_holes_do_as_expected(types)))
    print("linked pairs:", *linked_pairs(types).items(), sep="\n  ")
    print("apart or linked:", *sorted(apart_or_linked(types).items(), key=str), sep="\n  ")
    print("values it can hold:", dict(constant_values(polymers)))
    print("resting states:", *resting_states(with_a_switch(polymers)).most_common(), sep="\n  ")
    print("usual tools:", *sorted(what_usual_tools_see(polymers).items()), sep="\n  ")


if __name__ == "__main__":
    np.seterr(all="ignore")
    report()
