"""What the page needs to know about every polymer."""

import numpy as np
from basis import basis
from degree import DEGREES
from distinct import distinct
from find_eigenvectors import find_eigenvectors
from graph import graph
from laplacian import laplacian
from names import short_name
from polymers import OUTPUTS, shape
from swings import only_while_held, swings


def page_data():
    """[{...}] for every distinct polymer of one or two monomers."""
    rows = distinct(2)
    held = only_while_held(swings([polymer for polymer, _ in rows]))
    return [_describe(polymer, family, bool(one)) for (polymer, family), one in zip(rows, held)]


def _describe(polymer, family, held):
    names, matrix, signals = graph(polymer)
    return {
        "name": short_name(polymer).replace("-", "−"),
        "family": family,
        "shape": shape(polymer),
        "held": held,
        "kinds": [kind for kind in polymer.kinds for _ in range(OUTPUTS[kind])],
        "monomers": [number for number, kind in enumerate(polymer.kinds) for _ in range(OUTPUTS[kind])],
        "names": names,
        "signals": signals,
        "wires": matrix.astype(int).tolist(),
        "controls": _controls(polymer, names),
        "degrees": {count: _eigenvectors(matrix, signals, count) for count in DEGREES},
    }


def _controls(polymer, names):
    """[[listener, source]] for wires that close a switch."""
    ends = []
    for source, listener, does in polymer.wires:
        if does == "control":
            sender = source if isinstance(source, str) else f"{source[0]}{'y' if source[1] else ''}"
            ends.append([names.index(str(listener)), names.index(sender)])
    return ends


def _eigenvectors(matrix, signals, count):
    found = find_eigenvectors(laplacian(matrix, signals, count), signals if count != "out" else 0)
    _, listens = basis(found)
    result, start = [], 0
    for one in found:
        size = 1 + len(one.before)
        result.append(
            {
                "value": _number(one.value),
                "vectors": [[_number(value) for value in vector] for vector in (one.vector, *one.before)],
                "woken": [[_number(value) for value in row[:signals]] for row in listens[start : start + size]],
            }
        )
        start += size
    return result


def _number(value):
    """Three decimals. A complex number becomes a pair."""
    value = complex(value)
    real, imaginary = (
        int(part) if part == int(part) else part for part in np.round([value.real, value.imag], 4).tolist()
    )
    return [real, imaginary] if imaginary else real
