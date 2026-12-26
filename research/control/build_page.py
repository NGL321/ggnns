"""Write the page: `python -m research.control.build_page`. It makes page/index.html and page/data.js.

Its numbers are read from the tables, so write those first.
"""

import json
from html import escape
from pathlib import Path

import numpy as np

from research.control import summary
from research.control.noise import NOISY, best_guess
from research.control.page_text import APART, CONTROLLERS, GUESSERS, NOW_BEFORE_AND_SUM
from research.control.wirings import wirings
from research.control.worlds import BOTH, NONE, RAMP, STEADY, SWING_2, SWING_3, SWING_4, SWING_6, WORLDS
from research.control.write_hold import LEAK
from research.given import named
from research.look.page import build_page, drawn

PAGE = Path(__file__).parent / "page"
SCRIPTS = [
    *("../../weights/page/weighted.js", "../../weights/page/canvas.js"),
    *("lines.js", "world.js", "hold.js", "parts.js", "guess.js", "start.js"),
]
SOME_GAIN = 0.25


def with_colors(polymer, name, weights):
    """The polymer for the page, with these weights. The color of a wire is the sign of its weight."""
    wires = [
        (source, listener, does if does == "control" else int(np.sign(weight)))
        for (source, listener, does), weight in zip(polymer.wires, weights)
    ]
    return drawn(polymer, name) | {"wires": wires, "strengths": [float(f"{weight:.4g}") for weight in weights]}


def described(world):
    numbers = {part: getattr(world, part) for part in ("moves", "pushed", "shown")}
    return {"name": world.name, "says": world.says.replace("'", "’"), **numbers}


class Page:
    """What goes into data.js and into the gaps of the template."""

    def __init__(self):
        self.polymers = wirings()
        self.held, self.guesses = summary.held(), summary.guesses()

    def ready(self, name, world, push):
        """The polymer with its best weights for this world and this push, or with the weights that are given instead."""
        if isinstance(push, tuple):
            weights = push
        else:
            weights = next(row["weights"] for row in self.held[world.name, push] if row["wiring"] == name).split()
        return with_colors(named(name, self.polymers), name, list(map(float, weights)))

    def worlds(self):
        return [
            described(world) | {"polymers": [self.ready(name, world, push) for name, push in CONTROLLERS[world.name]]}
            for world in WORLDS
        ]

    def parts(self):
        """The keeper and the turner that predict together. For each, the neuron that the mixer hears, and how strongly."""
        polymer = self.ready(APART, WORLDS[0], BOTH)
        # the neurons are the mixer, the keeper, and the two of the turner
        keeper, turner = polymer["strengths"][:2]
        return {"world": described(WORLDS[0]), "polymer": polymer, "keeper": (1, keeper), "turner": (3, turner)}

    def hidden(self):
        result = []
        for noisy in NOISY:
            if noisy.world.name in GUESSERS:
                name, start, slopes = GUESSERS[noisy.world.name]
                polymer = named(name, self.polymers)
                some = [one + SOME_GAIN * slope for one, slope in zip(start, slopes)]
                shown = with_colors(polymer, name, some) | {"strengths": start}
                result.append(
                    described(noisy.world)
                    | {"shaken": noisy.shaken, "gain": best_guess(noisy).gain.ravel().tolist()}
                    | {
                        "polymer": shown,
                        "slopes": slopes,
                        "dials": [wire for wire, slope in enumerate(slopes) if slope],
                    }
                )
        return result

    def kinds_table(self):
        lines = []
        for push, says, needs in (
            (STEADY, "A steady push", "a keeper"),
            (RAMP, "A push that grows", "two keepers"),
            (SWING_4, "A swing of 4 steps", "a turner"),
            (BOTH, "A steady push and a swing of 4 steps", "a keeper and a turner"),
        ):
            name = summary.can_hold("obeys", push)[0]
            smallest = self.ready(name, WORLDS[0], push)
            lines.append(
                f"<tr><th>{says}</th><td>{needs}<small>{len(summary.can_cancel(push))} wirings</small></td>"
                f"<td><div data-polymer='{escape(json.dumps(smallest, ensure_ascii=False))}'></div><small>{_code(name)}</small></td></tr>"
            )
        if any(summary.can_cancel(push) for push in (SWING_2, SWING_3, SWING_6)):
            raise ValueError("The page says that no wiring cancels a swing of 2, 3 or 6 steps.")
        nothing = "<tr><th>A swing of 2, 3 or 6 steps</th><td>no monomer can do it<small>no wirings</small></td><td></td></tr>"
        return "".join(lines) + nothing

    def worlds_table(self):
        lines = []
        for world in WORLDS[1:]:
            cells = []
            for push in (NONE, STEADY, SWING_4):
                names = summary.can_hold(world.name, push)
                cells.append(f"<td>{len(names)}<small>{_code(names[0])}</small></td>")
            lines.append(
                f"<tr><th>{world.name.capitalize()}<small>{described(world)['says']}</small></th>{''.join(cells)}</tr>"
            )
        return "".join(lines)

    def guess_table(self):
        lines = []
        for noisy in NOISY:
            cells = []
            for monomers in (2, 3):
                best = self.guesses[noisy.world.name][monomers][0]
                cells.append(
                    f"<td>× {float(best['error over the smallest']):.2f}<small>{_code(best['wiring'])}</small></td>"
                )
            lines.append(
                f"<tr><th>{noisy.world.name.capitalize()}<small>{described(noisy.world)['says']}</small></th>{''.join(cells)}</tr>"
            )
        return "".join(lines)

    def gaps(self):
        seen = summary.moved_and_seen()
        keeper = next(row for row in self.held["obeys", STEADY] if row["wiring"] == "keeper(A)")
        gain = abs(float(keeper["weights"]))
        late = next(row for row in self.guesses["wanders"][2] if row["wiring"] == "keeper(mixer(A, ↩keeper))")
        everywhere = [
            name
            for name in summary.can_hold(WORLDS[0].name, STEADY)
            if all(name in summary.can_hold(world.name, STEADY) for world in WORLDS)
        ]
        if everywhere != [NOW_BEFORE_AND_SUM]:
            raise ValueError("The page says that only one wiring holds all five worlds against a steady push.")
        return {
            "WIRINGS": f"{len(self.polymers):,}",
            "STRAIGHT": str(sum("switch" not in polymer.kinds for polymer in self.polymers)),
            "KINDS": self.kinds_table(),
            "SILENTSTEADY": str(len(summary.silent(STEADY))),
            "SILENTSWING": str(len(summary.silent(SWING_4))),
            "HELDWORLDS": self.worlds_table(),
            "LATE": f"{100 * (float(late['error over the smallest']) - 1):.0f}%",
            "GUESSES": self.guess_table(),
            "SEEN": f"{100 * seen['the readout shows, random weights']:.0f}%",
            "STEERED": f"{100 * seen['A and B move, random weights']:.0f}%",
            "LEAKS": f"{100 * LEAK / (LEAK + gain):.0f}%",
        }


def _code(name):
    return f"<code>{escape(name.replace('-', '−'))}</code>"


def main():
    content = Page()
    build_page(PAGE, SCRIPTS, worlds=content.worlds(), parts=content.parts(), hidden=content.hidden())
    path = PAGE / "index.html"
    page = path.read_text(encoding="utf-8")
    for name, value in content.gaps().items():
        if "{{" + name + "}}" not in page:
            raise ValueError(f"The template has no gap for {name}.")
        page = page.replace("{{" + name + "}}", value)
    if "{{" in page:
        raise ValueError("A gap is still empty: " + page[page.index("{{") :][:40])
    path.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
