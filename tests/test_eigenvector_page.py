"""The page that draws every eigenvector: it is up to date, and its numbers and its own code are right."""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent.parent / "research" / "eigenvectors"
sys.path.insert(0, str(HERE))

from build_page import PAGE, build
from check_rules import off_the_axis, steps
from distinct import distinct
from swings import only_while_held, swings


def test_numbers_on_the_page_for_two_monomers():
    two = [(polymer, name) for polymer, name in distinct(2) if len(polymer.kinds) == 2]
    polymers = [polymer for polymer, _ in two]
    real = [np.abs(steps(polymer).imag).max() < 1e-7 for polymer in polymers]
    swinging = np.any(list((found := swings(polymers)).values()), axis=0)
    turning = np.array([off_the_axis(polymer) for polymer in polymers])
    held = [name for (_, name), one in zip(two, only_while_held(found)) if one]
    assert (len(two), sum(real)) == (149, 81)
    assert (swinging.sum(), (swinging & turning).sum(), (turning & ~swinging).sum()) == (76, 76, 10)
    assert sum("switch" in polymer.kinds for polymer, one in zip(polymers, turning & ~swinging) if one) == 8
    assert {name: held.count(name) for name in held} == {"Combiners": 6, "Gates": 6, "Ringers": 2}


def test_the_page_is_up_to_date():
    for name, text in build().items():
        assert (PAGE / name).read_text(encoding="utf-8") == text, "run build_page.py"


def test_every_polymer_that_the_page_asks_for_is_there():
    asked = re.findall(r'data-show="([^"]+)"', (PAGE / "template.html").read_text(encoding="utf-8"))
    asked += re.findall(r'one\.name === "([^"]+)"', (PAGE / "explorer.js").read_text(encoding="utf-8"))
    data = (PAGE / "data.js").read_text(encoding="utf-8")
    assert len(asked) == 6 and all(json.dumps(name, ensure_ascii=False) in data for name in asked)


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js to run the page's code")
def test_the_page_adds_up_the_parts_correctly():
    script = Path(__file__).parent / "add_up_answers.js"
    done = subprocess.run(["node", str(script)], capture_output=True, text=True, check=True)
    answers, worst = json.loads(done.stdout)
    assert answers == 71 and worst < 0.2  # the page keeps four decimals, and some answers grow into the hundreds
