"""Compile a C file once, and again when it changes. Hot loops of the explorations are in C, and this needs gcc."""

import ctypes
import subprocess
from pathlib import Path

SHARED = Path(__file__).parent / "fast"  # files that every exploration can include


def compiled(source):
    """The library made from this file. It goes into a folder `build` next to it, which isn't version controlled."""
    source = Path(source)
    library = source.parent / "build" / f"{source.stem}.so"
    parts = [source, *source.parent.glob("*.h"), *SHARED.glob("*.h")]
    if not library.exists() or library.stat().st_mtime < max(part.stat().st_mtime for part in parts):
        library.parent.mkdir(exist_ok=True)
        options = ["-O3", "-march=native", "-fopenmp", "-shared", "-fPIC", f"-I{SHARED}"]
        subprocess.run(["gcc", *options, "-o", library, source, "-lm"], check=True)
    return ctypes.CDLL(str(library))


def pointer(array):
    return array.ctypes.data_as(ctypes.c_void_p)
