"""Name what each neuron does with what it hears."""

from .hearing import Hearing
from .is_switch import is_switch
from .is_turner import is_turner


def monomers(flat):
    """The monomers of each neuron, as a tuple of names. A neuron can have several.

    keeper   hears itself
    turner   trades signals with a partner that pushes back with the opposite sign
    switch   has a sender that decides whether it can speak at all
    mixer    adds several senders
    relay    passes on one sender
    source   hears nobody
    """
    hearing = Hearing(flat)
    pushes = flat.push_values()
    return [_name(flat, hearing, neuron, pushes[neuron]) for neuron in range(len(flat.names))]


def _name(flat, hearing, neuron, push):
    found = []
    others = hearing.others(neuron)
    if len(others) < len(hearing.senders[neuron]):
        found.append("keeper")
    if is_turner(hearing, neuron):
        found.append("turner")
    if is_switch(flat, hearing, neuron, push):
        found.append("switch")
    if others and "turner" not in found and "switch" not in found:
        found.append("mixer" if len(others) > 1 else "relay")
    return tuple(found) or ("source",)
