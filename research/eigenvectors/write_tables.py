"""Write the eigenvectors and eigenvalues as tables: `python write_tables.py [largest]`.

    tables/eigenvectors.csv   every eigenvector of every distinct polymer of up to `largest` monomers (2)
    tables/eigenvalues.csv    the eigenvalues of every distinct polymer of up to three monomers

Complex numbers are written as Python writes them, such as 1-1j.
"""

import csv
import sys
from pathlib import Path

import numpy as np
from characteristic import characteristic
from degree import DEGREES
from distinct import distinct
from find_eigenvectors import find_eigenvectors
from graph import graph
from laplacian import laplacian
from loops import dials
from polymers import OUTSIDE, shape
from roots import roots
from swings import only_while_held, swings

TABLES = Path(__file__).parent / "tables"


def number(value):
    """Rounded, and without an imaginary part if there is none."""
    value = complex(np.round(value, 6) + 0.0)
    return f"{value.real:g}" if value.imag == 0 else f"{value:g}"


def eigenvector_rows(largest):
    places = [*OUTSIDE, *(f"{monomer}{port}" for monomer in range(largest) for port in ("", "y"))]
    yield ["polymer", "family", "shape", "degree", "eigenvalue", "one step multiplies by", "role", *places]
    for polymer, family in distinct(largest):
        names, matrix, signals = graph(polymer)
        for count in DEGREES:
            found = find_eigenvectors(laplacian(matrix, signals, count), signals if count != "out" else 0)
            for one in found:
                for vector, role in [
                    (one.vector, "eigenvector"),
                    *((some, "turns into the one above") for some in one.before),
                ]:
                    values = dict(zip(names, map(number, vector)))
                    yield [polymer, family, shape(polymer), count, number(one.value), number(one.step), role,
                           *(values.get(place, "") for place in places)]  # fmt: skip


def eigenvalue_rows():
    yield ["polymer", "monomers", "family", "shape", "dials", "swings only while a signal is held",
           *(f"degree {count}" for count in DEGREES)]  # fmt: skip
    rows = distinct(3)
    held = only_while_held(swings([polymer for polymer, _ in rows]))
    for (polymer, family), while_held in zip(rows, held):
        _, matrix, signals = graph(polymer)
        values = [roots(characteristic(laplacian(matrix, signals, count))) for count in DEGREES]
        lists = [" ".join(number(value) for value, often in some for _ in range(often)) for some in values]
        yield [
            polymer,
            len(polymer.kinds),
            family,
            shape(polymer),
            dials(matrix),
            "yes" if while_held else "no",
            *lists,
        ]


def write(name, rows):
    TABLES.mkdir(exist_ok=True)
    with open(TABLES / name, "w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerows(rows)


if __name__ == "__main__":
    write("eigenvectors.csv", eigenvector_rows(int(sys.argv[1]) if len(sys.argv) > 1 else 2))
    write("eigenvalues.csv", eigenvalue_rows())
