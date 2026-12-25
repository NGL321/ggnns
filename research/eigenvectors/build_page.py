"""Write the page with all eigenvectors: `python build_page.py`. It makes page/index.html and page/data.js."""

import json
from pathlib import Path

from page_data import page_data

PAGE = Path(__file__).parent / "page"
SCRIPTS = [
    "numbers.js",
    "layout.js",
    "drawing.js",
    "plane.js",
    "meaning.js",
    "equation.js",
    "answer.js",
    "explorer.js",
    "dial.js",
]


def read(name):
    return (PAGE / name).read_text(encoding="utf-8")


def build():
    """{file name: its text}"""
    page = read("template.html").replace("/*STYLE*/", read("style.css"))
    records = ",\n".join(json.dumps(one, separators=(",", ":"), ensure_ascii=False) for one in page_data())
    return {
        "index.html": page.replace("/*SCRIPT*/", "\n".join(map(read, SCRIPTS))),
        "data.js": f"const POLYMERS = [\n{records}\n];\n",
    }


if __name__ == "__main__":
    for name, text in build().items():
        (PAGE / name).write_text(text, encoding="utf-8")
