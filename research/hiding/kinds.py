"""The parts, sorted by what their neurons carry."""

from research.hiding.parts import holds, on_off, straight


def kinds():
    return {
        "holds amounts": [part for part in straight() if holds(part)],
        "passes amounts on": [part for part in straight() if not holds(part)],
        "on/off": on_off(),
    }


def some(parts, count, draw):
    return [parts[place] for place in draw.choice(len(parts), count, replace=False)]
