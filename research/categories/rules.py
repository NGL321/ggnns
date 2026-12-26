"""Rules for redrawing switches. Each changes a sketch, or returns False if it doesn't fit anywhere.

The first four can be read off the drawing. The others ask what never happens. That's tried with a few hundred random
signals and not proved, so whatever the rules lead to is compared with what the polymers really say.
"""

from fractions import Fraction
from functools import partial
from math import gcd

import numpy as np

from research.categories.meaning import UNIT
from research.categories.net import START, add_rows, packed
from research.categories.rational import ONE, earlier, first_step, later, scale
from research.categories.tune import tune


def slide_delays(sketch):
    """If everything reaches a switch late, it can just as well speak late."""
    for gate, (signal, controls) in sketch.gates.items():
        steps = min(
            (first_step(value) for row in (signal, *controls) for source, value in row if source != gate), default=0
        )
        if steps:
            _speak(sketch, gate, partial(_later_by, -steps), partial(_later_by, steps))
            return True
    return False


def slide_factors(sketch):
    """A larger signal gives a larger answer. How large a control is doesn't matter."""
    for gate, (signal, controls) in sketch.gates.items():
        plain = frozenset(_each(row, _divided, _shared_factor(row)) for row in controls)
        if plain != controls:
            sketch.gates[gate] = signal, plain
            return True
        factor = _shared_factor([pair for pair in signal if pair[0] != gate])
        if factor > 1:
            _speak_louder(sketch, gate, factor)
            return True
    return False


def _speak_louder(sketch, gate, factor):
    """The switch hears everything divided by a factor, and everyone else hears it that much louder."""
    signal, controls = sketch.gates[gate]
    sketch.gates[gate] = _others(signal, gate, partial(_divided, factor=factor)), controls
    sketch.redraw(lambda row: {s: scale(v, factor) if s == gate else v for s, v in row.items()})
    signal, controls = sketch.gates[gate]
    sketch.gates[gate] = tuple((s, _divided(v, factor) if s == gate else v) for s, v in signal), controls


def _later_by(steps, value):
    return later(value, steps) if steps > 0 else earlier(value, -steps)


def _speak(sketch, gate, inside, outside):
    """What the switch hears from others is changed by `inside`, and what others hear from it by `outside`. What it hears
    from itself stays as it is."""
    signal, controls = sketch.gates[gate]
    own = _others(signal, gate, inside), frozenset(_others(row, gate, inside) for row in controls)
    sketch.redraw(lambda row: {s: outside(v) if s == gate else v for s, v in row.items()})
    sketch.gates[gate] = own


def _others(row, gate, change):
    return tuple((source, value if source == gate else change(value)) for source, value in row)


def join_switches_in_a_row(sketch):
    """A switch that only hears another switch is one switch with the controls of both."""
    for gate, (signal, controls) in sketch.gates.items():
        if len(signal) != 1 or signal[0][0] not in sketch.gates or signal[0][0] == gate:
            continue
        before, (above, below) = signal[0]
        if below != (1,) or sum(map(bool, above)) != 1 or above[-1] < 0:
            continue
        steps, (first, more) = len(above) - 1, sketch.gates[before]
        if _is_a_ring(sketch, before):
            continue
        moved = tuple((source, scale(later(value, steps), above[-1])) for source, value in first)
        sketch.gates[gate] = moved, controls | {_each(row, later, steps) for row in more}
        return True
    return False


def _is_a_ring(sketch, gate):
    """True if this switch only hears another one, which only hears another one, and so on, in a circle."""
    seen = set()
    while gate in sketch.gates and gate not in seen:
        seen.add(gate)
        signal, _ = sketch.gates[gate]
        gate = signal[0][0] if len(signal) == 1 else None
    return gate in seen


def join_two_halves(sketch):
    """What's below 0 in a signal is the part above 0 minus the whole. So of two switches with opposite signals, one is enough."""
    for one, (signal, controls) in sketch.gates.items():
        for other, (opposite, more) in sketch.gates.items():
            if (
                one != other
                and not controls
                and not more
                and signal == _each(opposite, scale, -1)
                and repr(signal) > repr(opposite)
            ):
                sketch.replace(other, packed(add_rows({one: ONE}, signal, ((-1,), (1,)))))
                return True
    return False


def cut_what_never_matters(sketch, trial):
    """A wire that never makes a difference can go."""
    for gate, (signal, controls) in sketch.gates.items():
        comes, held = _heard(sketch, trial, gate)
        for row in sorted(controls, key=repr):
            others = [other for name, other in held.items() if name != row]
            if _says(trial, comes, others, gate):
                sketch.gates[gate] = signal, controls - {row}
                return True
            for source in _least_needed(row):
                if _says(trial, comes, [*others, held[row] - trial.carried[(gate, row), source]], gate):
                    sketch.gates[gate] = signal, controls - {row} | {_without(row, source)}
                    return True
        for source in _least_needed(signal):
            if _says(trial, comes - trial.carried[(gate, None), source], held.values(), gate):
                sketch.gates[gate] = _without(signal, source), controls
                return True
    return False


def drop_what_never_opens(sketch, trial):
    """A switch that never lets anything through says nothing."""
    return _replace(sketch, lambda gate: () if not trial.said[gate].any() else None)


def straighten_what_never_shuts(sketch, trial):
    """A switch that lets everything through is a relay."""

    def straight(gate):
        signal, _ = sketch.gates[gate]
        return signal if (trial.said[gate] == trial.total((gate, None), signal)).all() else None

    return _replace(sketch, straight)


def subtract_instead_of_shutting(sketch, trial):
    """If a control is either 0 or as large as the signal, shutting the switch is the same as subtracting the control."""
    for gate, (signal, controls) in sketch.gates.items():
        comes, held = _heard(sketch, trial, gate)
        for row in sorted(controls, key=repr):
            matters = (comes > 0) & ~_any((other > 0 for name, other in held.items() if name != row), comes)
            up = matters & (held[row] > 0)
            if not up.any() or held[row][matters & ~up].any():
                continue
            share = Fraction(float(comes[up][0] / held[row][up][0])).limit_denominator(1000)
            if share.denominator == 1 and (comes[up] == int(share) * held[row][up]).all():
                less = packed(add_rows(signal, row, ((-int(share),), (1,))))
                if _says(
                    trial, comes - int(share) * held[row], [other for name, other in held.items() if name != row], gate
                ):
                    sketch.gates[gate] = less, controls - {row}
                    return True
    return False


def look_through_open_switches(sketch, trial):
    """A control only counts when it's above 0. So there's no need for a switch in front of it that only cuts off the rest."""
    for gate, (signal, controls) in sketch.gates.items():
        comes, held = _heard(sketch, trial, gate)
        for row in sorted(controls, key=repr):
            matters = (comes > 0) & ~_any((other > 0 for name, other in held.items() if name != row), comes)
            for source, value in row:
                if source in sketch.gates and source != gate and not sketch.gates[source][1]:
                    direct = packed(add_rows(_without(row, source), sketch.gates[source][0], value))
                    if not (matters & ((trial.run(direct) > 0) != (held[row] > 0))).any():
                        sketch.gates[gate] = signal, controls - {row} | {direct}
                        return True
    return False


def push_as_early_as_possible(sketch, trial):
    """If nobody notices when the steady push begins, let it begin at once."""
    for gate, (signal, controls) in sketch.gates.items():
        comes, held = _heard(sketch, trial, gate)
        for row in (signal, *sorted(controls, key=repr)):
            value = dict(row).get(START)
            if value is None or not first_step(value) or len(row) == 1:
                continue
            early = packed(dict(row) | {START: earlier(value, 1)})
            if row is signal:
                if _says(trial, trial.run(early), held.values(), gate):
                    sketch.gates[gate] = early, controls
                    return True
            elif _says(
                trial, comes, [trial.run(early) if name == row else other for name, other in held.items()], gate
            ):
                sketch.gates[gate] = signal, controls - {row} | {early}
                return True
    return False


def play_fixed_tunes(sketch, trial):
    """What neither A nor B can change is a fixed tune, and straight wires can play it, too. Of a control that nobody can
    change, it only matters when it's up."""

    def steady(gate):
        said = trial.said[gate]
        return _tune_row(said[0] / UNIT) if (said == said[0]).all() else None

    if _replace(sketch, steady):
        return True
    for gate, (signal, controls) in sketch.gates.items():
        comes, held = _heard(sketch, trial, gate)
        for row in sorted(controls, key=repr):
            matters = (comes > 0) & ~_any((other > 0 for name, other in held.items() if name != row), comes)
            up, down = (matters & (held[row] > 0)).any(axis=0), (matters & (held[row] <= 0)).any(axis=0)
            if (up & down).any():
                continue
            if {source for source, _ in signal} == {START}:
                cut = _tune_row(np.where(up, 0, np.maximum(comes[0], 0)) / UNIT)
                if cut is not None:
                    sketch.gates[gate] = cut, controls - {row}
                    return True
            if (up | down).all():
                plain = _tune_row(up.astype(float))
                if plain is not None and plain != row:
                    sketch.gates[gate] = signal, controls - {row} | {plain}
                    return True
    return False


def join_equal_switches(sketch, trial):
    """Two switches that always say the same, maybe one of them later, are one."""
    for one in sketch.gates:
        for other in sketch.gates:
            if one == other:
                continue
            for steps in range(4):
                early, late = trial.said[one], trial.said[other]
                if (
                    not late[:, :steps].any()
                    and (late[:, steps:] == early[:, : early.shape[1] - steps]).all()
                    and (steps or _simpler(sketch, one, other))
                ):
                    sketch.replace(other, ((one, later(ONE, steps)),))
                    return True
    return False


def _heard(sketch, trial, gate):
    """The sum in the signal, and in each control, at every step."""
    signal, controls = sketch.gates[gate]
    return trial.total((gate, None), signal), {row: trial.total((gate, row), row) for row in controls}


def _says(trial, comes, held, gate):
    """True if the switch would say the same as it does if it heard this instead."""
    shut = _any((row > 0 for row in held), comes)
    return bool((np.where(shut, 0, np.maximum(comes, 0)) == trial.said[gate]).all())


SEEN = (slide_delays, slide_factors, join_switches_in_a_row, join_two_halves)
TRIED = (
    drop_what_never_opens,
    straighten_what_never_shuts,
    play_fixed_tunes,
    join_equal_switches,
    cut_what_never_matters,
    look_through_open_switches,
    subtract_instead_of_shutting,
    push_as_early_as_possible,
)


def _replace(sketch, find):
    for gate in sketch.gates:
        row = find(gate)
        if row is not None:
            sketch.replace(gate, row)
            return True
    return False


def _tune_row(values):
    value = tune(values)
    return None if value is None else packed({START: value})


def _simpler(sketch, one, other):
    def size(gate):
        signal, controls = sketch.gates[gate]
        return sum(map(len, (signal, *controls))), repr((signal, sorted(controls, key=repr)))

    return size(one) <= size(other)


def _least_needed(row):
    """The sources in a row, those first that it would be good to get rid of: other switches, then the push, then signals."""
    ranks = {"A": 2, "B": 2, START: 1}
    return [
        source
        for source, value in sorted(row, key=lambda pair: (ranks.get(pair[0], 0), -len(repr(pair[1])), repr(pair[1])))
    ]


def _any(masks, like):
    result = np.zeros(like.shape, bool)
    for mask in masks:
        result |= mask
    return result


def _without(row, source):
    return tuple(pair for pair in row if pair[0] != source)


def _each(row, change, argument):
    return tuple((source, change(value, argument)) for source, value in row)


def _divided(value, factor):
    return tuple(part // factor for part in value[0]), value[1]


def _shared_factor(row):
    return gcd(*(part for _, value in row for part in value[0])) or 1
