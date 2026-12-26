"""Write the page: `python -m research.categories.build_page`. It makes page/index.html and page/data.js.

Its numbers are read from the tables, so write those first.
"""

from html import escape
from pathlib import Path

from research.categories import summary
from research.categories.formula import formulas
from research.categories.joining import added, hears, in_a_row, with_a_loop
from research.categories.page_text import PARTS, RULES, STARS
from research.categories.properties import PROPERTIES, properties
from research.categories.simplify import simplify
from research.categories.survives import ADDING, FEEDING, JOINS, LOOPING, Kept
from research.given import all_polymers, short_name
from research.look.page import build_page, drawn

PAGE = Path(__file__).parent / "page"
SCRIPTS = ["explorer.js", "rules.js", "join.js", "swap.js", "start.js"]
SHOWN = 6  # polymers with the same meaning


def classes(rows, polymers):
    """Drawings that several polymers lead to, if the simplest one has at most two monomers, and a few others."""
    result = []
    for group in summary.by_drawing(rows).values():
        names = sorted((row["polymer"] for row in group), key=summary.simplicity)
        if not (len(names) > 1 and polymers[names[0]].kinds[2:] == ()) and not set(names) & set(STARS):
            continue
        first = next((name for name in names if name in STARS), names[0])
        others = [name for name in names if name != first]
        drawing, _ = simplify(polymers[first])
        result.append(
            drawn(polymers[first], first)
            | {
                "count": len(names),
                "formulas": [f"{name} = {what}" for name, what in formulas(drawing)],
                "others": [drawn(polymers[name], name) for name in _varied(others)],
            }
        )
    return sorted(
        result, key=lambda one: (len(one["kinds"]), "switch" in one["kinds"], summary.simplicity(one["name"]))
    )


def _varied(names):
    """A few that look as different as possible: every set of monomers gets its turn."""
    groups = {}
    for name in names:
        groups.setdefault(tuple(sorted(word for word in name.replace("(", " ").split() if word.isalpha())), []).append(
            name
        )
    line = [group[turn] for turn in range(SHOWN) for group in groups.values() if turn < len(group)]
    return sorted(line[:SHOWN], key=summary.simplicity)


def rules_for_the_page(rows, polymers):
    uses = summary.uses(rows)

    def picture(polymer):
        return polymer if isinstance(polymer, dict) else drawn(polymers[polymer], polymer)

    return [
        {"title": title, "used": uses.get(rule), "before": picture(before), "after": picture(after), "why": why}
        for title, rule, before, after, why in RULES
    ]


def joined(polymers):
    """For every pair of parts and way of joining: which properties the whole has, as a string of 0 and 1."""
    parts = [polymers[name] for name in PARTS]
    whole, places = [], []
    for one, first in enumerate(parts):
        places.append((LOOPING, one, one))
        whole.append(with_a_loop(first))
        for other, second in enumerate(parts):
            places += [(FEEDING, one, other), (ADDING, one, other)]
            whole += [in_a_row(first, second), added(first, second)]
    holds, own = _bits(properties(whole)), _bits(properties(parts))
    table = {join: [[""] * len(parts) for _ in parts] for join in JOINS}
    for (join, one, other), bits in zip(places, holds):
        table[join][one][other] = bits
    return {
        "parts": [
            drawn(part, name) | {"has": bits, "loops": hears(part, "B")} for name, part, bits in zip(PARTS, parts, own)
        ],
        "whole": [table[join] for join in JOINS],
        "properties": [{"name": name.replace("'", "’")} for name in PROPERTIES],
    }


def _bits(holds):
    return ["".join(str(int(holds[name][place])) for name in PROPERTIES) for place in range(len(holds["scales"]))]


def survival_table(found):
    lines = []
    for name, says in PROPERTIES.items():
        fed, summed, looped = (found[name, join] for join in JOINS)
        together = Kept(had=fed.had + summed.had, lost=fed.lost + summed.lost, examples=fed.examples + summed.examples)
        cells = _cell(together) + _cell(looped)
        lines.append(f"<tr><th>{name[0].upper()}{name[1:]}<small>{says}</small></th>{cells}</tr>")
    return "".join(lines).replace("'", "’")


def _cell(one):
    if not one.lost:
        return '<td class="kept"><b>kept</b></td>'
    example = escape(one.examples[0][0].replace("-", "−"))
    return f'<td class="gone"><b>lost in {100 * one.lost / one.had:.0f}%</b><small>such as <code>{example}</code></small></td>'


def main():
    rows, polymers = summary.read(), {short_name(polymer): polymer for polymer in all_polymers()}
    found = summary.survival()
    build_page(
        PAGE,
        SCRIPTS,
        classes=classes(rows, polymers),
        rules=rules_for_the_page(rows, polymers),
        joined=joined(polymers),
    )
    counts = summary.counts(rows)
    gaps = {
        "ALL": f"{counts['polymers']:,}",
        "MEANINGS": f"{counts['meaning']:,}",
        "WHOLE": f"{counts['whole numbers']:,}",
        "ONOFF": f"{counts['on or off']:,}",
        "EXPLAINED": f"{100 * counts['explained'] / counts['merges']:.1f}",
        "LEFT": str(counts["several drawings"]),
        "STRAIGHT": f"{100 * counts['straight'] / counts['merges']:.0f}",
        "SILENT": f"{counts['silent']:,}",
        "REPEATS": f"{counts['merges']:,}",
        "SURVIVAL": survival_table(found),
        "TRIED": f"{sum(one.had for one in found.values()):,}",
    }
    path = PAGE / "index.html"
    page = path.read_text(encoding="utf-8")
    for name, value in gaps.items():
        if "{{" + name + "}}" not in page:
            raise ValueError(f"The template has no gap for {name}.")
        page = page.replace("{{" + name + "}}", value)
    if "{{" in page:
        raise ValueError("A gap is still empty: " + page[page.index("{{") :][:40])
    path.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
