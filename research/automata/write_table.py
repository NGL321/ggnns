"""The machine behind every polymer: `python -m research.automata.write_table`.

Writes tables/polymers.csv. This takes about a quarter of an hour on two cores.
"""

import csv
import time
from pathlib import Path

import numpy as np

from research.automata.groups import circles, forgets_after, primes_of
from research.automata.growth import per_step, power, values_met
from research.automata.long_test import right_for_long
from research.automata.machine import SETTINGS, machines, pattern
from research.automata.slow import slow
from research.given import all_polymers, short_name

TABLE = Path(__file__).parent / "tables" / "polymers.csv"
MOST = 1000  # an endless machine is stopped here
FASTER = 1.3  # grows by a factor like this per step, even after 60,000 states
SLOW = 0.7  # an endless machine grows at least like time itself, so with a power below this, something isn't clear


def rows(polymers, say=print):
    start = time.time()
    found = machines(polymers, most=MOST)
    say(f"machines: {time.time() - start:.0f} s")
    for place in np.flatnonzero(~found.exact):
        machine = found.machines[place]
        if machine and not right_for_long(polymers[place], machine):
            found.machines[place] = None
    say(f"long test: {time.time() - start:.0f} s")
    endless = [place for place, machine in enumerate(found.machines) if machine is None]
    values = dict(zip(endless, values_met([polymers[place] for place in endless])))
    say(f"endless ones: {time.time() - start:.0f} s")
    numbers, parts, result = {}, {}, []
    for place, polymer in enumerate(polymers):
        machine = found.machines[place]
        row = {
            "polymer": short_name(polymer),
            "monomers": len(polymer.kinds),
            "states": len(machine) if machine else "no end",
        }
        if machine:
            shape = pattern(machine)
            if shape not in parts:
                parts[shape] = _parts(machine)
            row |= {
                "machine": numbers.setdefault(shape, len(numbers) + 1),
                "proved": "yes" if found.exact[place] else "tested",
            }
            row |= parts[shape] | _in_slow_motion(machine)
        else:
            row |= _growth(values[place], found.met[place])
        result.append(row)
    say(f"parts: {time.time() - start:.0f} s")
    return [{name: row.get(name, "") for name in COLUMNS} for row in result]


COLUMNS = [
    "polymer", "monomers", "states", "proved", "machine", "forgets after", "circles", "unbreakable",
    *(f"settles with {name}" for name in SETTINGS), "still knows", "power", "factor",
]  # fmt: skip


def _parts(machine):
    """Either after how many steps it has forgotten everything, or its prime circles, and the size of what can't be taken
    apart into circles. If all of them are empty, it only holds."""
    after = forgets_after(machine)
    if after is not None:
        return {"forgets after": after}
    groups = circles(machine)
    cores = {group.core for group in groups} - {1}
    primes = {prime for group in groups for prime in primes_of(len(group.turns) // group.core)}
    return {"circles": " ".join(map(str, sorted(primes))), "unbreakable": " ".join(map(str, sorted(cores)))}


def _in_slow_motion(machine):
    """What the readout ends up doing for each setting if nothing else came before, and how many situations are left."""
    settled = slow(machine)
    said = {
        f"settles with {name}": _text(settled.says[settled.leads[0][number]]) for number, name in enumerate(SETTINGS)
    }
    return said | {"still knows": "" if settled.is_a_gate else len(settled)}


def _text(values):
    return " ".join(f"{value:g}" for value in values)


def _growth(values, told_apart):
    """From the values of the neurons if all of them can be told apart as far as that was tested, otherwise from those that
    can. If those hardly become more, it isn't clear whether they end."""
    known = told_apart > 0
    met = values if (values[known] == told_apart[known]).all() else told_apart
    factor = per_step(met)
    if factor > FASTER:
        return {"factor": f"{factor:.2f}"}
    return {"power": f"{power(met)[-1]:.2f}" if power(met)[-1] > SLOW else "unclear"}


if __name__ == "__main__":
    TABLE.parent.mkdir(exist_ok=True)
    written = rows(all_polymers(), lambda text: print(text, flush=True))
    with TABLE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, COLUMNS)
        writer.writeheader()
        writer.writerows(written)
