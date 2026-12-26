"""Run the samples in the docs, and compare what they print with what the docs say."""

import re
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import pytest

import polymer

ROOT = Path(__file__).parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
BLOCK = re.compile(r"^```(\w*)\n(.*?)^```$", re.MULTILINE | re.DOTALL)
LINK = re.compile(r"\]\(([^)#]+)\)")


@pytest.mark.parametrize("page", PAGES, ids=lambda page: page.stem)
def test_samples_print_what_the_page_says(page, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    names, printed = {}, ""
    for language, block in BLOCK.findall(page.read_text()):
        if language == "python":
            output = StringIO()
            with redirect_stdout(output):
                exec(block, names)
            printed = output.getvalue()
        elif language == "text":
            assert printed == block


@pytest.mark.parametrize("page", PAGES, ids=lambda page: page.stem)
def test_links_lead_somewhere(page):
    for link in LINK.findall(page.read_text()):
        if "://" not in link:
            assert (page.parent / link).exists(), link


@pytest.mark.parametrize("name", polymer.__all__)
def test_reference_names_everything_public(name):
    reference = (ROOT / "docs" / "reference.md").read_text()
    assert re.search(rf"`{name}\b", reference), f"docs/reference.md doesn't mention {name}"


def test_every_exploration_is_on_the_research_page():
    page = (ROOT / "docs" / "polymer-research.md").read_text()
    for write_up in (ROOT / "research").glob("*/README.md"):
        assert f"../research/{write_up.parent.name}/README.md" in page, f"{write_up.parent.name} is missing"
