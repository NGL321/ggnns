"""Put a page together. All research pages share this look."""

import json
from pathlib import Path

LOOK = Path(__file__).parent
SHARED = ["page.js", "polymer.js", "run.js", "trace.js"]


def build_page(folder, scripts, **data):
    """Writes index.html and data.js into the folder.

    folder    has template.html, the scripts, and style.css if the page needs styles of its own
    scripts   their names, in order. The shared ones come first
    data      each name becomes a constant in data.js, in capitals
    """
    folder = Path(folder)
    own_style = folder / "style.css"
    style = _read(LOOK / "style.css") + (_read(own_style) if own_style.exists() else "")
    code = [_read(LOOK / name) for name in SHARED] + [_read(folder / name) for name in scripts]
    page = _read(folder / "template.html").replace("/*STYLE*/", style).replace("/*SCRIPT*/", "\n".join(code))
    (folder / "index.html").write_text(page, encoding="utf-8")
    lines = [f"const {name.upper()} = {_write(value)};" for name, value in data.items()]
    (folder / "data.js").write_text("\n".join(lines) + "\n", encoding="utf-8")


def drawn(polymer, name):
    """What the page needs to draw and run a polymer."""
    return {"name": name.replace("-", "−"), "kinds": polymer.kinds, "wires": polymer.wires}


def _read(path):
    return path.read_text(encoding="utf-8")


def _write(value):
    """One line per item for lists of polymers, so that changes can be followed in the history."""
    if isinstance(value, list) and value and isinstance(value[0], dict):
        return "[\n" + ",\n".join(_line(one) for one in value) + "\n]"
    return _line(value)


def _line(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False)
