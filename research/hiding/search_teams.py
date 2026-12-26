"""Find the parts in a network whose neurons are shared."""

import numpy as np

from research.hiding.cut import loudest
from research.hiding.same_wiring import same_wiring
from research.hiding.together import groups
from research.hiding.units import HALF


def teams_by_weights(between):
    """Members of a team hear the same neurons, and the same neurons hear them.

    So an occasion is: everyone whom one neuron excites, or inhibits, and everyone who excites or inhibits one neuron.
    """
    strong = loudest(between.size) * np.median(np.abs(between)) / HALF
    excites, inhibits = between > strong, between < -strong
    return groups(np.hstack([excites, inhibits, excites.T, inhibits.T]))


def teams_at_work(on):
    """Members of a team are on at the same time."""
    return groups(on.T.copy())


def wires_between(teams, shared):
    """The matrix of the smaller network, with one neuron for each team: teams × teams, and teams × signals."""
    member = np.zeros((len(shared.between), len(teams)), np.float32)
    for number, team in enumerate(teams):
        member[team, number] = 1
    listens = (member / member.sum(axis=0)).T
    return member, _round(listens @ shared.between @ member), _round(listens @ shared.outside)


def found_parts(teams, shared):
    """Which parts of the crowd are there again, with all their wires? Start from where the answer is read."""
    if not teams:
        return np.zeros(len(shared.crowd.parts), bool)
    member, between, outside = wires_between(teams, shared)
    return np.array([_is_there(number, member, between, outside, shared) for number in range(len(shared.crowd.parts))])


def _is_there(number, member, between, outside, shared):
    part, read = shared.crowd.parts[number], shared.member[:, shared.crowd.first[number]]
    fits = read @ member / np.maximum(member.sum(axis=0), read.sum())
    if fits.max() < 0.5:
        return False
    used = _heard_by(int(fits.argmax()), between, part.neurons)
    others = np.delete(outside[used], [2 * number, 2 * number + 1], axis=1)
    if len(used) != part.neurons or others.any():
        return False
    wires = np.hstack([between[np.ix_(used, used)], outside[used, 2 * number : 2 * number + 2]])
    return same_wiring(part.wires[:, :-1].astype(int), wires.astype(int))


def _heard_by(readout, between, most):
    """The readout, everyone it hears, everyone they hear, and so on."""
    used = [readout]
    for team in used:
        used += [heard for heard in np.flatnonzero(between[team]) if heard not in used]
        if len(used) > most:
            break
    return used


def _round(wires):
    return np.where(np.abs(wires) > 0.5, np.sign(wires), 0)
