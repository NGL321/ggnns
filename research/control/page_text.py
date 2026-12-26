"""The polymers that the page shows.

CONTROLLERS  {world: [(polymer, its weights, or the push that they are made for), ...]}
GUESSERS     {hidden: (polymer, what the weight of each wire is with the dial at 0, by how much it changes with the dial)}
"""

from research.control.worlds import BOTH, NONE, STEADY, SWING_4

NOW_AND_SUM = "mixer(A, keeper(A))"
NOW_BEFORE_AND_SUM = "mixer(A, mixer(A, keeper(A)))"

CONTROLLERS = {
    "obeys": [
        ("relay(A)", (-0.5,)),
        ("keeper(A)", STEADY),
        ("turner(A)", SWING_4),
        (NOW_AND_SUM, STEADY),
        ("keeper(1st of turner(A))", BOTH),
        ("keeper(mixer(A, keeper(A)))", (0.82, 0.025, -0.24, -0.67)),  # the search found slower ones
    ],
    "adds up": [
        ("relay(A)", NONE),
        (NOW_AND_SUM, STEADY),
        (NOW_BEFORE_AND_SUM, STEADY),
        ("mixer(1st of turner(A), 2nd of the same turner)", SWING_4),
    ],
    "swings": [
        ("relay(A)", NONE),
        (NOW_AND_SUM, STEADY),
        (NOW_BEFORE_AND_SUM, STEADY),
        ("mixer(A, 2nd of turner(A))", SWING_4),
    ],
    "has a mass": [
        ("mixer(A, relay(A))", NONE),
        (NOW_BEFORE_AND_SUM, STEADY),
        ("mixer(A, 2nd of turner(A))", SWING_4),
    ],
    "runs away": [
        ("relay(A)", NONE),
        (NOW_AND_SUM, STEADY),
        (NOW_BEFORE_AND_SUM, STEADY),
        ("mixer(1st of turner(A), 2nd of the same turner)", SWING_4),
    ],
}
APART = "mixer(keeper(A), 2nd of turner(A))"
GUESSERS = {
    # both mixers: a share g of the reading, and the rest of what the other one said
    "wanders": ("mixer(A, mixer(A, ↩1st mixer))", (0, 1, 0, 1), (1, -1, 1, -1)),
    # the mixer compares, and a share g of what's left turns the turner
    "swings": ("turner(mixer(A, 1st of ↩turner))", (0, 1, -1), (-1, 0, 0)),
}
