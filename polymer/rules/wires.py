"""A list of wires, as three matching columns."""

from typing import NamedTuple

import numpy as np


class Wires(NamedTuple):
    """Which listener each wire reaches, which sender it leaves, and which number it uses.

    Two wires that use the same number share one weight.
    """

    listener: np.ndarray
    sender: np.ndarray
    number: np.ndarray
