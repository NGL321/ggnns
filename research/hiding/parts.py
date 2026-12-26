"""Every polymer that can be hidden."""

from functools import cache

import numpy as np

from research.given import STRONG, all_polymers, short_name, weights
from research.hiding.part import Part
from research.hiding.routes import on_a_route
from research.hiding.running import run
from research.hiding.signals import signals

STEPS = 400


@cache
def straight():
    """No switch. They say something, and nothing in them runs away."""
    return [part for part in _parts(with_switch=False) if _says_something(part) and _radius(part) <= 1 + 1e-9]


@cache
def on_off():
    """With switches, and every neuron only ever says 0 or 1."""
    return [part for part, polymer in _switched() if _only_0_or_1(polymer) and _says_something(part)]


def holds(part):
    """Does a straight part keep anything for good?"""
    return _radius(part) > 0.5  # with weights of 1 and -1, every eigenvalue has a size of 0 or 1 here


def _parts(with_switch):
    for polymer in all_polymers():
        wires, switches = weights(polymer)
        if switches.any() == with_switch:
            yield Part(short_name(polymer), wires, on_off=False)


def _switched():
    """In an on/off part, a control pushes with -1. That's enough, because a signal is never larger than 1."""
    for polymer in all_polymers():
        wires, switches = weights(polymer)
        if switches.any():
            yield Part(short_name(polymer), np.where(wires == -STRONG, -1, wires), on_off=True), (wires, switches)


def _only_0_or_1(polymer):
    """Run the polymer itself, with strict switches, and look at every neuron."""
    wires, switches = polymer
    controls = wires == -STRONG
    adds, values = np.where(controls, 0, wires), np.zeros(len(wires))
    for outside in _long_signal():
        heard = np.concatenate([values, outside])
        values, shut = adds @ heard, (controls & (heard > 0)).any(axis=1)
        values = np.where(switches, np.where(shut, 0, np.maximum(values, 0)), values)
        if not np.isin(values, (0, 1)).all():
            return False
    return True


def _says_something(part):
    """Every neuron has to say something, and to matter for the answer. And the answer has to change."""
    said = np.concatenate(list(run(part.wires, part.respond, _long_signal()[None])))[20:]
    return np.ptp(said[:, 0]) > 0 and said.any(axis=0).all() and (on_a_route(part.wires) == part.wires).all()


def _radius(part):
    return np.abs(np.linalg.eigvals(part.wires[:, : part.neurons])).max()


@cache
def _long_signal():
    return signals(np.random.default_rng(0), 1, STEPS)[0]
