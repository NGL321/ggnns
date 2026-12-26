"""Search a linear version for every polymer with a switch: `python -m research.koopman.write_table`.

Writes tables/polymers.csv. This takes about an hour on two cores.
"""

import csv
import time
from pathlib import Path

import numpy as np

from research.given import all_polymers, short_name, with_a_switch
from research.koopman.closing import closing
from research.koopman.gates import limited_memories
from research.koopman.realize import realize
from research.koopman.settings import NAMES
from research.koopman.spectrum import spectrum

TABLE = Path(__file__).parent / "tables" / "polymers.csv"
SMALL = 8  # up to this size, the matrices are written out exactly and their eigenvalues are worked out


def rows(polymers, say=print):
    start = time.time()
    found = closing(polymers)
    say(f"linear versions: {time.time() - start:.0f} s")
    weighted = closing(polymers, as_weight=True)
    say(f"the same with -20: {time.time() - start:.0f} s")
    speaks = np.flatnonzero(found.size != 0)
    limited = dict(zip(speaks.tolist(), limited_memories([polymers[place] for place in speaks])))
    say(f"gates: {time.time() - start:.0f} s")
    result = []
    for place, polymer in enumerate(polymers):
        size = int(found.size[place])
        result.append(
            {
                "polymer": short_name(polymer),
                "monomers": len(polymer.kinds),
                "numbers needed": _size(size),
                "with short words": " ".join(map(str, found.by_length[place])) if size > 0 else "",
                "for 60 and 100 steps": " ".join(str(abs(one)) for one in found.grew[:, place]) if size < 0 else "",
                "gates with limited memory": " ".join("yes" if one else "no" for one in limited.get(place, [])),
                "numbers needed with -20": _size(int(weighted.size[place])),
                **eigenvalues(polymer, size),
            }
        )
    say(f"eigenvalues: {time.time() - start:.0f} s")
    return result


def _size(size):
    return "no end" if size < 0 else "says nothing" if size == 0 else size


def eigenvalues(polymer, size):
    """{setting: "1:1 4:2 0:1"} means one eigenvalue 1, two 4th roots of 1, and one 0. A + stands for those off the circle."""
    texts = {f"eigenvalues with {name}": "" for name in NAMES}
    if not 0 < size <= SMALL:
        return texts
    for longest in (3, 4, 5):
        linear = realize(polymer, longest)
        if len(linear.measurements) == size:
            break
    else:
        return texts
    for name, matrix in zip(NAMES, linear.matrices):
        roots, zeros, others = spectrum(matrix)
        parts = [f"{order}:{count}" for order, count in roots.items()]
        texts[f"eigenvalues with {name}"] = " ".join(
            parts + [f"0:{zeros}"] * bool(zeros) + [f"+:{others}"] * bool(others)
        )
    return texts


if __name__ == "__main__":
    TABLE.parent.mkdir(exist_ok=True)
    written = rows(with_a_switch(all_polymers()), lambda text: print(text, flush=True))
    with TABLE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, written[0].keys())
        writer.writeheader()
        writer.writerows(written)
