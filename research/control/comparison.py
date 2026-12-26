"""What has to be exact in a polymer that guesses? The comparison of its guess with the reading, and nothing else."""

import numpy as np

from research.control.larger import PLACE_AND_SPEED
from research.control.noise import NOISY, best_guess_tested, test
from research.control.strengths import with_strengths
from research.control.wirings import wirings
from research.given import named

OFF = 0.05
STEPS = np.geomspace(0.02, 0.8, 24)  # for the dials
FINE = np.geomspace(0.0005, 0.1, 24)

# hidden: (name, polymer or None, its weights for the dials g and h). The comparison is always 1 and -1
WITH_DIALS = {
    "wanders": ("keeper(mixer(A, ↩keeper))", lambda g, h: (g, 1, -1)),
    "swings": ("turner(mixer(A, 1st of ↩turner))", lambda g, h: (-g, 1, -1)),
    "drifts": (PLACE_AND_SPEED, lambda g, h: (1, g, 1, 1, -1, h)),
}


def comparisons():
    """{hidden: errors with the best dials, with dials off by 5%, and with a comparison off by 5%}. The errors are given as
    multiples of the smallest possible one, and "off" is the worse of too much and too little."""
    polymers, result = wirings(), {}
    for noisy in NOISY:
        if noisy.world.name in WITH_DIALS:
            polymer, weights = WITH_DIALS[noisy.world.name]
            polymer = named(polymer, polymers) if isinstance(polymer, str) else polymer
            result[noisy.world.name] = _errors(polymer, weights, noisy)
    return result


def _errors(polymer, weights, noisy):
    def errors(some):
        return test(with_strengths([polymer] * len(some), some), noisy) / best_guess_tested(noisy)

    dials = [(g, h) for g in STEPS for h in FINE]
    g, h = dials[int(np.argmin(errors([weights(*pair) for pair in dials])))]
    right = weights(g, h)
    signal = [source for source, _, _ in polymer.wires].index("A")
    dials_off = [weights(g * one, h * other) for one, other in ((1 + OFF, 1 - OFF), (1 - OFF, 1 + OFF))]
    comparison_off = [
        [weight * (by if wire == signal else 1) for wire, weight in enumerate(right)] for by in (1 + OFF, 1 - OFF)
    ]
    return float(errors([right])[0]), float(errors(dials_off).max()), float(errors(comparison_off).max())
