"""Rules: the patterns a cable can be wired in, one rule per axis."""

from .axis import Axis
from .combine import combine
from .copy import Copy, copy
from .each import Each, each
from .every import Every, every
from .full import Full, full
from .listed import Listed
from .pick import Pick, pick
from .ring import Ring, ring
from .rule import Rule
from .rule_key import rule_key
from .slide import Slide, slide
from .wires import Wires

__all__ = [
    "Axis",
    "Copy",
    "Each",
    "Every",
    "Full",
    "Listed",
    "Pick",
    "Ring",
    "Rule",
    "Slide",
    "Wires",
    "combine",
    "copy",
    "each",
    "every",
    "full",
    "pick",
    "ring",
    "rule_key",
    "slide",
]
