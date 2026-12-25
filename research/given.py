"""What every exploration starts from: how polymers are built, and nothing about what they do.

Explorations are packages, so run them from the top folder: `python -m research.topology.check`.
"""

import sys
from pathlib import Path

HERE = Path(__file__).parent
for folder in ("simple_polymers", "eigenvectors"):
    if str(HERE / folder) not in sys.path:
        sys.path.append(str(HERE / folder))

from joined import INPUTS, OUTPUTS, OUTSIDE, Polymer  # noqa: F401
from list_polymers import list_polymers
from names import short_name
from wires import STRONG, weights  # noqa: F401


def all_polymers(largest=3):
    """Every wiring of up to this many monomers."""
    return [polymer for size in range(1, largest + 1) for polymer in list_polymers(size)]


def with_a_switch(polymers):
    return [polymer for polymer in polymers if "switch" in polymer.kinds]


def named(name, polymers):
    """The polymer with this short name."""
    return next(polymer for polymer in polymers if short_name(polymer) == name)
