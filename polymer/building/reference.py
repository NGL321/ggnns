"""A handle on some neurons in a shape."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Reference:
    """Where to find the neurons, and how many there are along each axis.

    The builder's methods return references, and cables run between them.
    """

    path: tuple
    size: tuple

    def __str__(self):
        return ".".join(self.path)
