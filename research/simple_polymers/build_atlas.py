"""Write the atlas, a page with every polymer of two monomers: `python build_atlas.py`."""

import json
from pathlib import Path

from census import census
from families import family
from shape import shape

ATLAS = Path(__file__).parent / "atlas"
SCRIPTS = ["simulate.js", "draw.js", "page.js"]


def build():
    polymers = [
        {"kinds": polymer.kinds, "wires": polymer.wires, "family": family(behaviors), "shape": shape(polymer)}
        for polymer, behaviors, is_new in census(2)[2]
        if is_new
    ]
    polymers.sort(key=lambda one: (["line", "two routes", "loop"].index(one["shape"]), one["kinds"]))
    page = (ATLAS / "template.html").read_text(encoding="utf-8")
    page = page.replace("/*STYLE*/", (ATLAS / "style.css").read_text(encoding="utf-8"))
    page = page.replace("/*DATA*/", json.dumps(polymers, separators=(",", ":")))
    return page.replace("/*SCRIPT*/", "\n".join((ATLAS / name).read_text(encoding="utf-8") for name in SCRIPTS))


if __name__ == "__main__":
    (ATLAS / "index.html").write_text(build(), encoding="utf-8")
