"""The family of a polymer, read from its eigenvectors."""

from answers import answers
from characteristic import characteristic
from graph import graph
from roots import roots

TINY = 1e-7


def read_family(polymer):
    """For polymers without a switch. Nothing is run and nothing is tested."""
    return sort_out(answers(polymer))


def read_from_eigenvalues(polymer):
    """The same without the eigenvectors: as if a signal woke up every pattern, and all could be seen."""
    _, matrix, signals = graph(polymer)
    steps = {root: often for root, often in roots(characteristic(matrix[signals:, signals:]))}
    straight = next((step for step in steps if abs(step - 1) < TINY), 1)
    return sort_out({"A": {**steps, straight: steps.get(straight, 0) + 1}})


def sort_out(heard):
    """The family for {signal: {what one step multiplies by: how often}}, where every signal is held."""
    signals = [heard[name] for name in "AB" if heard.get(name)]
    if not signals:
        return "Silent"
    if any(abs(step) > 1 + TINY for one in heard.values() for step in one):
        return "Run away"
    if _keeps_time(heard.get("on", {})):
        return "Clocks"
    if all(abs(step) < TINY for one in signals for step in one):
        return "Change detectors"
    kinds = {_what_stays(one) for one in signals}
    return next(name for name in ("Holders", "Echoes", "Growers", "Ringers", "Combiners") if name in kinds)


def _lasting(one):
    """(how often 1 occurs, how often each other number occurs that neither fades nor grows)"""
    turning = [often for step, often in one.items() if abs(abs(step) - 1) < TINY and abs(step - 1) > TINY]
    return next((often for step, often in one.items() if abs(step - 1) < TINY), 0), turning


def _keeps_time(push):
    straight, turning = _lasting(push)
    return bool(turning) and max(straight, *turning) == 1


def _what_stays(one):
    """What a tap leaves behind. A held signal adds 1 to how often 1 occurs, since the signal itself stays."""
    straight, turning = _lasting(one)
    if straight > 2 or max(turning, default=0) > 1:
        return "Growers"
    if straight == 2:
        return "Echoes" if turning else "Holders"
    return "Ringers" if turning else "Combiners"
