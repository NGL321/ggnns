"""An observer with four monomers. The second mixer compares, one keeper holds the speed, and the other one the place."""

from research.given import Polymer

PLACE_AND_SPEED = Polymer(
    kinds=("keeper", "mixer", "mixer", "keeper"),
    sources=(((1, 0),), ((2, 0), (3, 0)), ("A", (0, 0)), ((2, 0),)),
    signs=((1,), (1, 1), (1, 1), (1,)),
)
