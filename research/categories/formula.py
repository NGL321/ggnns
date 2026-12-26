"""A drawing as formulas in LaTeX. z means one step later, and on is the steady push."""

from research.categories.net import START
from research.categories.rational import multiply

ENDING_WITH_THE_STEADY_PUSH = ((1, -1), (1,))  # a pulse at the start, times 1 / (1 - z), is the steady push


def formulas(drawing):
    """[(name, what it is)]: the readout first, then every switch."""
    readout, gates = drawing
    return [(r"\text{readout}", _row(readout))] + [
        (_name(number), _gate(signal, controls)) for number, (signal, controls) in enumerate(gates)
    ]


def _gate(signal, controls):
    comes = rf"\underbrace{{{_row(signal)}}}_{{\text{{comes in}}}}"
    if not controls:
        return rf"\Big[\,{comes}\,\Big]"
    shut = "".join(
        rf"\;\Big|\;\underbrace{{{_row(row)}}}_{{\htmlClass{{gate}}{{\text{{shuts it}}}}}}" for row in controls
    )
    return rf"\Big[\,{comes}{shut}\,\Big]"


def _row(row):
    if not row:
        return "0"
    result = ""
    for source, value in row:
        if source == START:
            value = multiply(value, ENDING_WITH_THE_STEADY_PUSH)
        minus = _leads_with_minus(value)
        factor = _fraction(tuple(-part for part in value[0]) if minus else value[0], value[1])
        name = _name(source)
        term = name if factor == "1" else rf"{factor}\,{name}"
        result += (r" - " if minus else r" + " if result else "") + (_colored(term, minus))
    return result.strip()


def _colored(term, minus):
    return rf"\htmlClass{{neg}}{{{term}}}" if minus else term


def _name(source):
    if isinstance(source, int):
        return rf"\htmlClass{{gate}}{{S_{{{source + 1}}}}}"
    return r"\text{on}" if source == START else source


def _leads_with_minus(value):
    return next(part for part in value[0] if part) < 0


def _fraction(above, below):
    if below == (1,):
        text = _polynomial(above)
        return text if sum(map(bool, above)) == 1 else rf"({text})"
    return rf"\dfrac{{{_polynomial(above)}}}{{{_polynomial(below)}}}"


def _polynomial(parts):
    result = ""
    for power, part in enumerate(parts):
        if not part:
            continue
        variable = "" if not power else "z" if power == 1 else f"z^{{{power}}}"
        size = "" if abs(part) == 1 and power else str(abs(part))
        sign = "-" if part < 0 else "+" if result else ""
        result += f"{sign}{size}{variable}"
    return result
