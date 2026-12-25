"""Fixed weights as text."""

import numpy as np


def describe_fixed(fixed):
    """The fixed weights, if there are few enough to say something about the cable."""
    if fixed is None:
        return "learned"
    values = sorted({float(f"{value:.4g}") for value in np.ravel(fixed)})
    return str(values) if len(values) <= 2 else "fixed"
