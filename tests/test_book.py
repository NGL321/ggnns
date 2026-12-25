"""The book: its two pages match their source, and nothing in it points nowhere."""

import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

BOOK = Path(__file__).parent.parent / "book"
sys.path.insert(0, str(BOOK))

from build import build


@pytest.mark.parametrize("name", ["index.html", "net.js"])
def test_pages_match_their_source(name):
    assert (BOOK / name).read_text(encoding="utf-8") == build()[name], "run python book/build.py"


def test_every_place_has_one_name():
    names = re.findall(r'\sid="([^"]+)"', build()["index.html"])
    assert len(names) == len(set(names))


def test_links_inside_the_book_lead_somewhere():
    page = build()["index.html"]
    names = set(re.findall(r'\sid="([^"]+)"', page))
    assert set(re.findall(r'href="#([^"]+)"', page)) <= names


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js to read the scripts")
def test_scripts_can_be_read():
    subprocess.run(["node", "--check", str(BOOK / "net.js")], check=True)
