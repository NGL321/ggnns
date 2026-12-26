"""Write the page: `python -m research.switching.build_page`. It makes page/index.html and page/data.js."""

from fractions import Fraction
from math import lcm
from pathlib import Path

import numpy as np

from research.given import all_polymers, short_name, weights, with_a_switch
from research.look.page import build_page, drawn
from research.switching.film import films, frame, wires_between_neurons
from research.switching.growth import (
    ERASES,
    GROWS,
    growth_per_step,
    largest_eigenvalue,
    multiplied,
    steps_until_gone,
    verdict,
)
from research.switching.statistics import promised, watch

from null_space import null_space  # isort: skip

PAGE = Path(__file__).parent / "page"
SCRIPTS = ["matrix.js", "explorer.js", "loop.js", "pump.js", "start.js"]
START = "turner(switch(A, 1st of ↩turner))"
LONGEST = 13
OF_THREE = 9  # for every combination of what the best frame promises and what the film does
ALWAYS = (
    "mixer(on, mixer(↩1st mixer, -switch(↩1st mixer, A)))",
    "mixer(A, mixer(on, -switch(↩1st mixer, ↩2nd mixer)))",
    "mixer(A, -2nd of turner(switch(↩mixer, 1st of ↩turner)))",
)


def chosen(polymers):
    """Everything of up to two monomers that keeps switching, and some of three for each way to be right or wrong."""
    some = [film for film in watch(polymers)[0] if len(film.shut) <= LONGEST]
    picked = {film.polymer for film in some if len(polymers[film.polymer].kinds) < 3}
    picked |= {place for place, polymer in enumerate(polymers) if short_name(polymer) in ALWAYS}
    groups = {}
    for film in some:
        groups.setdefault((promised(film), verdict(film.growth)), set()).add(film.polymer)
    for places in groups.values():
        large = sorted(places - picked, key=lambda place: _plain(polymers[place]))
        picked |= {large[at] for at in np.linspace(0, max(0, len(large) // 6 - 1), OF_THREE).astype(int) if large}
    return [polymers[place] for place in sorted(picked)]


def _plain(polymer):
    name = short_name(polymer)
    return "on" in name.replace("1st of", ""), name.count("-"), len(name), name


def described(polymer):
    matrix = wires_between_neurons(polymer)
    return {
        **drawn(polymer, short_name(polymer)),
        "neurons": _names(polymer),
        "matrix": matrix.tolist(),
        "films": [_film(polymer, matrix, setting) for setting in range(4)],
    }


def _names(polymer):
    """What the page calls each neuron. The second neuron of a turner has its own row."""
    names = []
    for kind in polymer.kinds:
        name = (
            kind
            if polymer.kinds.count(kind) == 1
            else f"{kind} {1 + sum(one.startswith(kind) and 'side' not in one for one in names)}"
        )
        names += [name, f"{name}, 2nd side"] if kind == "turner" else [name]
    assert len(names) == len(weights(polymer)[1])
    return names


def _film(polymer, matrix, setting):
    found = films([polymer], setting)
    period = int(found.period[0])
    if not 0 < period <= LONGEST:
        return None
    shut = found.shut[0, :period].tolist()
    frames = [frame(matrix, one) for one in shut]
    growth, whole = growth_per_step(frames), multiplied(frames)
    does = verdict(growth)
    result = {
        "shut": shut,
        "best": [round(largest_eigenvalue(one), 2) for one in frames],
        "does": does,
        "growth": round(growth, 2),
        "gone": steps_until_gone(frames) if does == ERASES else 0,
        "values": _dots(np.concatenate([np.linalg.eigvals(one.astype(float)) for one in frames])),
        "roots": _dots(_roots(whole, period)),
    }
    lasting = None if does in (ERASES, GROWS) else _lasting(whole)
    return result | ({"returns": lasting} if lasting else {})


def _roots(whole, period):
    """Eigenvalues of the film laid out as one matrix: all roots of those of the whole period."""
    values = np.linalg.eigvals(whole.astype(float))
    turns = np.exp(2j * np.pi * np.arange(period) / period)
    return np.concatenate(
        [
            (0 if abs(value) < 1e-3 else abs(value) ** (1 / period) * np.exp(1j * np.angle(value) / period)) * turns
            for value in values
        ]
    )


def _dots(values):
    return [list(one) for one in sorted({(round(value.real, 3) + 0.0, round(value.imag, 3) + 0.0) for value in values})]


def _lasting(whole):
    """A nudge of small whole numbers that comes back as it was, or upside down."""
    for sign in (1, -1):
        for vector in null_space(whole.astype(float) - sign * np.eye(len(whole))).T:
            parts = [Fraction(value).limit_denominator(64) for value in vector]
            scale = lcm(*(part.denominator for part in parts))
            numbers = np.array([int(part * scale) for part in parts], dtype=object)
            if (whole @ numbers == sign * numbers).all():
                return numbers.tolist()
    return None


if __name__ == "__main__":
    everyone = with_a_switch(all_polymers())
    build_page(PAGE, SCRIPTS, start=START, polymers=[described(polymer) for polymer in chosen(everyone)])
