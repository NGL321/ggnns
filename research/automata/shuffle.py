"""The shortest words that put a set of states in a certain order.

Think of several copies of one polymer in different states. All of them hear the same signals. If no two of them ever end
up in the same state, a word that brings them back to the states where they started can only change their places.
"""

from collections import Counter

NOTHING, A = 0, 1


def all_orders(machine, states, settings=(NOTHING, A)):
    """{places: word} for every order that some word leads to. places[i] is where the copy from states[i] ends up, as a
    place in `states`. Every word is as short as possible."""
    came = {states: None}
    line = [states]
    for at in line:
        for setting in settings:
            after = tuple(machine.leads[state][setting] for state in at)
            if len(set(after)) == len(after) and after not in came:
                came[after] = at, setting
                line.append(after)
    home = {state: place for place, state in enumerate(states)}
    return {tuple(home[state] for state in at): _word(came, at) for at in line if set(at) == set(states)}


def _word(came, at):
    word = []
    while came[at]:
        at, setting = came[at]
        word.append(setting)
    return tuple(word[::-1])


def rounds(places):
    """How long the circles are that a change of places is made of, the longest first."""
    left, result = set(range(len(places))), []
    while left:
        place, size = left.pop(), 1
        start = place
        while (place := places[place]) != start:
            left.discard(place)
            size += 1
        result.append(size)
    return tuple(sorted(result, reverse=True))


def simplest(orders):
    """The shortest word that passes everyone on, and the shortest that swaps just two, with the change that each makes.

    Together they make every order."""
    size = len(next(iter(orders)))
    by_length = sorted(orders, key=lambda places: (len(orders[places]), places))
    circle = next(places for places in by_length if rounds(places) == (size,))
    swap = next(places for places in by_length if Counter(rounds(places)) == {2: 1, 1: size - 2})
    return circle, swap
