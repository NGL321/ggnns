"""Write the page: `python -m research.automata.build_page`. It makes page/index.html and page/data.js.

Its numbers are read from tables/polymers.csv, so write that first.
"""

from html import escape
from pathlib import Path

import numpy as np

from research.automata import summary
from research.automata.groups import circles
from research.automata.growth import values_met
from research.automata.loops import has_a_double_loop, has_inhibition_in_a_loop
from research.automata.machine import machines
from research.automata.shuffle import all_orders, simplest
from research.automata.slow import slow
from research.given import all_polymers, short_name
from research.look.page import build_page, drawn

PAGE = Path(__file__).parent / "page"
SCRIPTS = ["moves.js", "explorer.js", "shuffle.js", "growth.js", "start.js"]
START = "relay(switch(A, ↩relay))"
SHUFFLES = "turner(switch(switch(A, 2nd of ↩turner), 2nd of ↩turner))"
MOST = 20  # states of a machine in the explorer
OF_THREE = 7  # polymers of three monomers for each kind of machine
HIGH = 3  # higher powers of time are counted together
GROUPS = {
    "forgets": "Forgets after a few steps",
    "holds": "Holds",
    "circles": "Turns in circles",
    "unbreakable": "Has a part that can’t be split",
}
GROWING = {
    "keeper(A)": "One counter: like t",
    "turner(A)": "Two numbers: like t²",
    "keeper(keeper(A))": "A counter of counts: like t³",
    "keeper(keeper(keeper(A)))": "Three in a row: like t⁶",
    "turner(mixer(A, -1st of ↩turner))": "Everything leaves a trace",
}
UNBREAKABLE = {60: "A₅", 360: "A₆", 2520: "A₇", 20160: "A₈"}


def chosen(rows):
    """One polymer for each machine of up to two monomers, all that the text shows, and some of three of every kind."""
    fits = [row for row in rows if row.states and 1 < row.states <= MOST]
    picked, seen = {}, set()
    for row in sorted(fits, key=lambda row: (row.monomers, len(row.polymer))):
        if row.monomers < 3 and row.machine not in seen:
            seen.add(row.machine)
            picked[row.polymer] = row
    shown = (
        {row.polymer for _, row in [*summary.primes(rows).values(), *summary.gates(rows).values()]}
        | set(latches(rows))
        | {START, SHUFFLES}
    )
    picked |= {row.polymer: row for row in fits if row.polymer in shown}
    for kind in GROUPS:
        large = sorted(
            (row for row in fits if row.monomers == 3 and row.kind == kind), key=lambda row: _plain(row.polymer)
        )
        places = np.linspace(0, max(0, len(large) // 6 - 1), OF_THREE).astype(int)
        picked |= {large[place].polymer: large[place] for place in places if large}
    return sorted(
        picked.values(), key=lambda row: (list(GROUPS).index(row.kind), row.monomers, len(row.polymer), row.polymer)
    )


def _plain(name):
    return "on" in name.replace("1st of", ""), name.count("-"), len(name), name


def latches(rows, most=5):
    """The simplest polymers that still know something in slow motion, one for each machine."""
    result, seen = {}, set()
    for row in sorted((row for row in rows if row.situations > 1), key=lambda row: (row.monomers, _plain(row.polymer))):
        if row.machine not in seen and len(result) < most:
            seen.add(row.machine)
            result[row.polymer] = row
    return result


def described(row, polymer, machine):
    settled = slow(machine)
    return {
        **drawn(polymer, row.polymer),
        "group": GROUPS[row.kind],
        "leads": machine.leads,
        "says": _short(machine.says),
        "forgets": row.forgets,
        "circles": row.circles,
        "unbreakable": row.unbreakable,
        "slow": {
            "leads": settled.leads,
            "says": [_short(said) for said in settled.says],
            "knows": not settled.is_a_gate,
        },
    }


def _short(values):
    return [int(value) if value == int(value) else value for value in values]


def shuffling(machine):
    """The five states and the two changes of places that the page plays with."""
    states = circles(machine)[0].states
    orders = all_orders(machine, states)
    circle, swap = simplest(orders)
    return {"leads": machine.leads, "home": states, "circle": circle, "swap": swap}, orders


def filled(rows, polymers, orders, circle, swap):
    """What goes into the gaps of the template."""
    finite = [row for row in rows if row.states]
    counts = summary.kinds(rows)
    gates = [row for row in finite if row.situations == 1 and all(len(said) == 1 for said in row.settled)]
    knows = [row for row in finite if row.situations > 1]
    turning = [polymers[row.polymer] for row in finite if row.circles or row.unbreakable]
    return {
        "ALL": f"{len(rows):,}",
        "FINITE": f"{len(finite):,}",
        "MACHINES": f"{len({row.machine for row in finite}):,}",
        "ENDLESS": f"{sum(counts['endless']):,}",
        "WINDOW": str(max(row.forgets for row in finite if not row.has_a_switch and row.forgets is not None)),
        "PRIMES": _primes(rows),
        "CIRCLE": str(len(orders[circle])),
        "SWAP": str(len(orders[swap])),
        "FARTHEST": str(max(map(len, orders.values()))),
        "GATES": f"{len(gates):,}",
        "KINDS": str(len(summary.gates(rows))),
        "GATELIST": _gates(rows),
        "RHYTHMS": f"{len(finite) - len(gates) - len(knows):,}",
        "KNOWS": f"{len(knows):,}",
        "LATCHES": _latches(rows),
        "GROWTHTABLE": _growth(rows),
        "INHIBITED": f"{100 * sum(map(has_inhibition_in_a_loop, turning)) / len(turning):.0f}",
        "DOUBLE": f"{sum(map(has_a_double_loop, polymers.values())):,}",
        "PROVED": f"{sum(row.proved for row in finite):,}",
        "TESTED": f"{sum(not row.proved for row in finite):,}",
    }


def _link(name):
    text = escape(name.replace("-", "−"))
    return f'<button type="button" class="link" data-show="{text}"><code>{text}</code></button>'


def _primes(rows):
    lines = []
    holds = [row for row in rows if row.kind == "holds"]
    lines.append(("Flip-flop", "holds one bit", len(holds), summary.simplest(holds)))
    for part, (count, row) in summary.primes(rows).items():
        if part in UNBREAKABLE:
            size = {60: 5, 360: 6, 2520: 7, 20160: 8}[part]
            lines.append((UNBREAKABLE[part], f"every even reordering of {size} states, {part:,} in all", count, row))
        else:
            lines.append((f"Circle of {part}", f"back in place every {part} rounds", count, row))
    body = "\n".join(
        f"<tr><td><b>{name}</b><small>{does}</small></td><td>{_link(row.polymer)}</td><td>{count:,}</td></tr>"
        for name, does, count, row in lines
    )
    return f'<table><thead><tr><th scope="col">Part</th><th scope="col">Smallest polymer with it</th><th scope="col">Polymers</th></tr></thead><tbody>\n{body}\n</tbody></table>'


def _gates(rows):
    cards = []
    for name, (count, row) in summary.gates(rows).items():
        lamps = "".join(
            f'<i data-on="{int(said != ("0",))}" title="{setting}"></i>'
            for setting, said in zip(("nothing", "A", "B", "A and B"), row.settled)
        )
        cards.append(
            f'<div class="gate"><b>{name}</b><span class="lamps">{lamps}</span>{_link(row.polymer)}<br>{count:,} polymers</div>'
        )
    return "\n".join(cards)


def _latches(rows):
    items = "".join(f"<li>{_link(name)}</li>" for name in latches(rows))
    return f"<ul>{items}</ul>"


def _growth(rows):
    counts = summary.growth(rows)
    powers = sorted(power for power in counts if not isinstance(power, str))
    high = sum(counts[power] for power in powers if power > HIGH)
    lines = [
        (f"like t{'' if power == 1 else f'<sup>{power}</sup>'}", counts[power]) for power in powers if power <= HIGH
    ]
    lines += [
        (f"like t<sup>{HIGH + 1}</sup> or faster", high),
        ("by a constant factor per step", counts[summary.FACTOR]),
    ]
    lines.append(("too slowly to be sure that there's no end", counts[summary.UNCLEAR]))
    body = "\n".join(f"<tr><td>{how}</td><td>{count:,}</td></tr>" for how, count in lines)
    return f'<table><thead><tr><th scope="col">States grow</th><th scope="col">Polymers</th></tr></thead><tbody>\n{body}\n</tbody></table>'


if __name__ == "__main__":
    everything = summary.read()
    by_name = {short_name(polymer): polymer for polymer in all_polymers()}
    some = chosen(everything)
    found = machines([by_name[row.polymer] for row in some]).machines
    shuffle, words = shuffling(machines([by_name[SHUFFLES]]).machines[0])
    growing = values_met([by_name[name] for name in GROWING])
    build_page(
        PAGE,
        SCRIPTS,
        polymers=[described(row, by_name[row.polymer], machine) for row, machine in zip(some, found)],
        start=START,
        shuffle=shuffle,
        growth=[
            {"name": name.replace("-", "−"), "label": label, "met": met[met > 0].tolist()}
            for (name, label), met in zip(GROWING.items(), growing)
        ],
    )
    page = PAGE / "index.html"
    text = page.read_text(encoding="utf-8")
    for gap, value in filled(everything, by_name, words, tuple(shuffle["circle"]), tuple(shuffle["swap"])).items():
        text = text.replace("{{" + gap + "}}", value)
    page.write_text(text, encoding="utf-8")
