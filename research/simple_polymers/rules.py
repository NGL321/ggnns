"""What a polymer must contain to do something."""

from shape import shape

HOLDS = {"keeper", "turner"}


def _holds(polymer):
    return bool(HOLDS & {*polymer.kinds}) or shape(polymer) == "loop"


def _switches(polymer):
    return "switch" in polymer.kinds


def _counts(polymer):
    """A keeper that sits on a control can close or open a switch after a while."""
    return _switches(polymer) and "keeper" in polymer.kinds


RULES = {
    "level": ("a keeper, a turner or a loop", _holds),
    "echo": ("a keeper, a turner or a loop", _holds),
    "rhythm": ("a keeper, a turner or a loop", _holds),
    "gated": ("a switch", _switches),
    "gated memory": ("a switch, and a keeper, a turner or a loop", lambda one: _switches(one) and _holds(one)),
    "change": ("two routes, a loop, or a keeper with a switch", lambda one: shape(one) != "line" or _counts(one)),
    "chooses": ("a loop with a switch, or a keeper with a switch", lambda one: _switches(one) and _holds(one)),
    "own rhythm": ("a turner or a loop", lambda one: "turner" in one.kinds or shape(one) == "loop"),
}
