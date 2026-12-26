"""Two polymers with four monomers, for what three can't do."""

from research.given import Polymer

# a controller: it adds up what's off now, what was off one step ago, and the sum of all that was ever off
NOW_BEFORE_AND_SUM = Polymer(
    kinds=("mixer", "mixer", "relay", "keeper"),
    sources=(("A", (1, 0)), ((2, 0), (3, 0)), ("A",), ("A",)),
    signs=((1, 1), (1, 1), (1,), (1,)),
)

# an observer: the second mixer compares, one keeper holds the speed, and the other one the place
PLACE_AND_SPEED = Polymer(
    kinds=("keeper", "mixer", "mixer", "keeper"),
    sources=(((1, 0),), ((2, 0), (3, 0)), ("A", (0, 0)), ((2, 0),)),
    signs=((1,), (1, 1), (1, 1), (1,)),
)
