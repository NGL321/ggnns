"""Write the page: `python -m research.koopman.build_page`. It makes page/index.html and page/data.js.

Its numbers are read from tables/polymers.csv, so write that first.
"""

from pathlib import Path
from statistics import median

import numpy as np

from research.given import all_polymers, short_name, with_a_switch
from research.koopman import summary
from research.koopman.realize import realize
from research.koopman.spectrum import spectrum
from research.koopman.whole_numbers import Runner
from research.look.page import build_page, drawn

PAGE = Path(__file__).parent / "page"
SCRIPTS = ["onoff.js", "slices.js", "explorer.js", "tables.js", "start.js"]
CLOCK = "relay(switch(A, ↩relay))"
SMALL = 8  # numbers that a polymer on the page has at most
OF_THREE = 6  # polymers of three monomers for every size
SHOWN = 10  # sizes with a bar of their own
WORDS = {6: "six", 7: "seven", 8: "eight"}
MEANS = {
    "0": "forgotten after a few steps",
    "1": "held for good",
    "−1": "comes back every 2 steps",
    "±i": "comes back every 4 steps",
    "3rd roots of 1": "comes back every 3 steps",
    "6th roots of 1": "comes back every 6 steps",
    summary.OTHER: "a rhythm of 5, 7 or more steps",
    summary.ABOVE: "grows",
}


def chosen(rows, polymers):
    """All small ones of up to two monomers, and some of three for every size."""
    fits = [row for row in rows if row.size and row.size <= SMALL and any(row.kinds)]
    picked = {row.polymer for row in fits if row.monomers < 3}
    for size in range(2, SMALL + 1):
        large = sorted((row.polymer for row in fits if row.monomers == 3 and row.size == size), key=_plain)
        picked |= {large[place] for place in np.linspace(0, max(0, len(large) // 6 - 1), OF_THREE).astype(int) if large}
    return [polymers[name] for name in polymers if name in picked]


def _plain(name):
    return "on" in name.replace("1st of", ""), name.count("-"), len(name), name


def described(polymer):
    linear = next(one for longest in (3, 4, 5) if len((one := realize(polymer, longest)).measurements) <= SMALL)
    return {
        **drawn(polymer, short_name(polymer)),
        "measurements": linear.measurements,
        "start": _short(linear.start),
        "matrices": [[_short(row) for row in matrix] for matrix in linear.matrices],
        "readout": _short(linear.readout),
        "eigenvalues": [_list(matrix) for matrix in linear.matrices],
    }


def _short(values):
    """Whole numbers stay whole."""
    return [int(value) if value == int(value) else round(float(value), 6) for value in values]


def _list(matrix):
    """All eigenvalues in words, like "1, ±i, 0 (twice)"."""
    roots, zeros, others = spectrum(matrix)
    parts = []
    for order, count in roots.items():
        name = summary.KINDS.get(str(order), f"{order}th roots of 1")
        parts.append(name + _times(count // {1: 1, 2: 1}.get(order, _together(order))))
    return ", ".join(parts + ["0" + _times(zeros)] * bool(zeros) + ["some above 1"] * bool(others))


def _together(order):
    return sum(np.gcd(order, turn) == 1 for turn in range(1, order))


def _times(count):
    return "" if count == 1 else " (twice)" if count == 2 else f" ({count} times)"


def clock_table(polymer):
    """What the clock says after a past and a future: every past is a row and every future a column."""
    run = Runner(polymer)
    pasts = {"nothing": (), "A": (1,), "A, A": (1, 1), "A, A, A": (1, 1, 1), "A × 4": (1,) * 4, "A × 5": (1,) * 5}
    futures = {"now": (), "after A": (1,), "after A, A": (1, 1), "after A × 3": (1,) * 3, "after A × 4": (1,) * 4}
    entries = [[run.readout(run.start, (*past, *future)) for future in futures.values()] for past in pasts.values()]
    return {"rows": list(pasts), "columns": list(futures), "entries": entries}


def filled(rows):
    """What goes into the gaps of the template."""
    rule, sizes = summary.rule(rows), summary.sizes(rows)
    closes, speak = sum(sizes.values()), len(rows)
    kinds, worked_out = summary.eigenvalue_kinds(rows)
    small = sum(count for size, count in sizes.items() if size <= SHOWN)
    return {
        "CLOSES": f"{closes:,}",
        "SPEAK": f"{speak:,}",
        "SHARE": f"{100 * closes / speak:.0f}",
        "MEDIAN": f"{median(sizes.elements()):.0f}",
        "TEN": str(SHOWN),
        "TENSHARE": f"{100 * small / closes:.0f}",
        "YY": f"{rule[True, True]:,}",
        "YN": f"{rule[True, False]:,}",
        "NY": f"{rule[False, True]:,}",
        "NN": f"{rule[False, False]:,}",
        "HELD": f"{rule[True, True] + rule[False, False]:,}",
        "LEFT": WORDS.get(rule[True, False] + rule[False, True], str(rule[True, False] + rule[False, True])),
        "BARS": _bars(sizes),
        "DEPTH": f"Three steps back and three ahead show everything that matters in {100 * summary.enough(rows, 3):.0f}% of them.",
        "EIGENTABLE": _eigenvalue_table(kinds, worked_out),
        "WORKEDOUT": f"{worked_out:,}",
    }


def _bars(sizes):
    shown = {size: sizes[size] for size in range(min(sizes), SHOWN + 1)}
    shown["more"] = sum(count for size, count in sizes.items() if size > SHOWN)
    most = max(shown.values())
    return "\n".join(
        f'<div><span>{size if size == "more" else f"{size} numbers"}</span><i style="--w:{100 * count / most:.1f}%"></i><b>{count:,}</b></div>'
        for size, count in shown.items()
    )


def _eigenvalue_table(kinds, worked_out):
    rows = "\n".join(
        f"<tr><td>{kind}</td><td>{means}</td><td>{100 * kinds[kind] / worked_out:.0f}%</td></tr>"
        for kind, means in MEANS.items()
        if kinds[kind]
    )
    head = '<thead><tr><th scope="col">Eigenvalue</th><th scope="col">What it does</th><th scope="col">Polymers that have it</th></tr></thead>'
    return f"<table>{head}<tbody>\n{rows}\n</tbody></table>"


if __name__ == "__main__":
    everything = summary.read()
    by_name = {short_name(polymer): polymer for polymer in with_a_switch(all_polymers())}
    items = [described(polymer) for polymer in chosen(everything, by_name)]
    build_page(PAGE, SCRIPTS, polymers=items, clock_table=clock_table(by_name[CLOCK]))
    page = PAGE / "index.html"
    text = page.read_text(encoding="utf-8")
    for gap, value in filled(everything).items():
        text = text.replace("{{" + gap + "}}", value)
    page.write_text(text, encoding="utf-8")
