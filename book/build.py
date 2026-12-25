"""Put the book together: `python book/build.py` writes index.html and net.js from the files in source/."""

from pathlib import Path

BOOK = Path(__file__).parent
SOURCE = BOOK / "source"


def build():
    """Returns {file name: text}. Chapters and scripts go in the order of their numbers."""
    chapters = sorted((SOURCE / "chapters").glob("*.html"))
    scripts = sorted((SOURCE / "scripts").glob("*.js"))
    page = [SOURCE / "head.html", SOURCE / "style.css", SOURCE / "contents.html", *chapters, SOURCE / "end.html"]
    return {"index.html": _join(page), "net.js": _join(scripts)}


def _join(files):
    return "".join(file.read_text(encoding="utf-8") for file in files)


if __name__ == "__main__":
    for name, text in build().items():
        (BOOK / name).write_text(text, encoding="utf-8")
