"""Write the page: `python -m research.wavelets.build_page`. It makes page/index.html and page/data.js.

It reads tables/weights.csv and tables/prediction.json, so write those first.
"""

import csv
import json
from pathlib import Path

import numpy as np

from research.look.page import build_page
from research.wavelets.pieces import SIGNALS
from research.wavelets.write_tables import TABLES

PAGE = Path(__file__).parent / "page"
SCRIPTS = ["shapes.js", "haar.js", "nested.js", "pieces.js", "training.js", "start.js"]
EVERY = 200  # rounds between two snapshots
SAMPLES = {"photo lines": 1, "jumps": 96, "swings": 117, "noise": 0}  # close to the medians


def gains():
    """One bar for each weight matrix: what a tenth of the numbers holds, without and with trees."""
    with (TABLES / "weights.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    bars = []
    for row in rows:
        plain, best = float(row["as it is"]), float(row["best wavelet trees"])
        name = row["weights"][0].upper() + row["weights"][1:]
        bars.append(
            f'<div><span>{name}</span><span class="both"><i style="width:{100 * best:.1f}%"></i>'
            f'<i style="width:{100 * plain:.1f}%"></i></span><b>+{100 * (best - plain):.1f}</b></div>'
        )
    return "\n".join(bars)


def signals():
    result = {}
    for name, place in SAMPLES.items():
        one = SIGNALS[name](np.random.default_rng(4))[place]
        one = (one - one.mean()) / one.std()
        result[name.replace("lines", "line")] = one.round(3).tolist()
    return result


def prediction():
    found = json.loads((TABLES / "prediction.json").read_text(encoding="utf-8"))
    return {
        "every": EVERY,
        "rhythms": [found["first"]["rhythms"], found["second"]["rhythms"]],
        "first": found["first"]["history"],
        "second": found["second"]["history"],
        "free": found["first"]["carries on"],
        "heard": 40,
        "cued": found["cued"]["rhythms"],
        "cueoff": found["cued"]["loop, cue off"],
        "cueon": found["cued"]["loop, cue on"],
    }


if __name__ == "__main__":
    build_page(PAGE, SCRIPTS, signals=signals(), prediction=prediction())
    page = PAGE / "index.html"
    page.write_text(page.read_text(encoding="utf-8").replace("{{GAINS}}", gains()), encoding="utf-8")
