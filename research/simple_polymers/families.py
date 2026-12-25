"""Families of polymers, named by what they do."""

FAMILIES = [
    ("Run away", {"runs away"}),
    ("Choosers", {"chooses"}),
    ("Clocks", {"own rhythm"}),
    ("Change detectors", {"change"}),
    ("Gated holders", {"level", "gated"}),
    ("Gated holders", {"level", "gated memory"}),
    ("Holders", {"level"}),
    ("Echoes", {"echo"}),
    ("Growers", {"growth"}),
    ("Ringers", {"rhythm"}),
    ("Gates", {"gated"}),
    ("Combiners", {"passes"}),
    ("Silent", {"silent"}),
]


def family(behaviors):
    """The first family that fits. The rarer and the more specific ones come first."""
    return next(name for name, needed in FAMILIES if needed <= behaviors)
