"""A vertex with another shape inside it."""

from dataclasses import dataclass, field


@dataclass
class PlacedShape:
    """A saved shape, used once or several times.

    shape         the shape inside
    copies        how many side by side; 0 means one, with no extra axis
    own           True if each copy has its own weights
    plugs         {open end: Reference}: whose neurons stand in for each open end
    weights_from  a Reference to neurons whose values become the learned weights
    """

    shape: object
    copies: int = 0
    own: bool = False
    plugs: dict = field(default_factory=dict)
    weights_from: object = None

    @property
    def extra_axis(self):
        """Copies add one axis in front of every end."""
        return (self.copies,) if self.copies else ()
