"""Put the page together."""

import html
import json
from importlib.resources import files

SCRIPTS = [
    "rules.js",
    "network.js",
    "sheet.js",
    "block.js",
    "edges.js",
    "layout.js",
    "route.js",
    "wires.js",
    "paint.js",
    "camera.js",
    "graph_view.js",
    "bands.js",
    "matrix_entries.js",
    "matrix_view.js",
    "panel.js",
    "main.js",
]


def build_page(title, networks):
    """One HTML file with the styles, the scripts and the networks inside."""
    page = files(__package__) / "page"

    def read(name):
        return (page / name).read_text(encoding="utf-8").rstrip()

    scripts = "\n\n".join(f"<script>\n{read(name)}\n</script>" for name in SCRIPTS)
    data = json.dumps(networks, separators=(",", ":")).replace("</", "<\\/")
    text = read("page.html")
    for place, content in {
        "{{title}}": html.escape(title),
        "{{style}}": read("style.css"),
        "{{networks}}": data,
        "{{scripts}}": scripts,
    }.items():
        text = text.replace(place, content)
    return text + "\n"
