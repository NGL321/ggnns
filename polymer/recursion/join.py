"""One thing that a step connects."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Join:
    """Connections of one kind, from everything behind one end to everything behind another.

    kind     what kind of connections they are
    source   the path of a part of the step, or the name of a port if the end is in a hole
    target   the same for the other end
    first    the place of the first of them in the list that the step was made from
    """

    kind: str
    source: object
    target: object
    first: int
