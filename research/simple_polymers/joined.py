"""One way to join a few monomers."""

from dataclasses import dataclass
from functools import cached_property

OUTSIDE = ("A", "B", "on")  # two signals, and a steady push of 1
INPUTS = {"relay": 1, "mixer": 2, "switch": 2, "keeper": 1, "turner": 1}
OUTPUTS = {"relay": 1, "mixer": 1, "switch": 1, "keeper": 1, "turner": 2}


@dataclass(frozen=True)
class Polymer:
    """Monomers, and what each of them hears.

    kinds     the kind of every monomer; the first one is read out
    sources   for every monomer, one source per input: "A", "B", "on", or (monomer, output).
              A switch hears its signal first and its control second
    signs     for every monomer, +1 or -1 per input
    """

    kinds: tuple
    sources: tuple
    signs: tuple

    @cached_property
    def wires(self):
        """[(source, listener, what the wire does)]: +1, -1, or "control"."""
        return [
            (source, listener, "control" if self.kinds[listener] == "switch" and place else sign)
            for listener, (sources, signs) in enumerate(zip(self.sources, self.signs))
            for place, (source, sign) in enumerate(zip(sources, signs))
        ]

    def __str__(self):
        def name(source):
            return source if source in OUTSIDE else f"{source[0]}{'y' if source[1] else ''}"

        parts = []
        for number, (kind, sources, signs) in enumerate(zip(self.kinds, self.sources, self.signs)):
            heard = ", ".join(("-" if sign < 0 else "") + name(source) for source, sign in zip(sources, signs))
            parts.append(f"{number}: {kind}({heard})")
        return "; ".join(parts)
