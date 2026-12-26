"""How a polymer is wired back to itself."""


def comes_back(polymer, place, does):
    """True if this monomer hears itself again through one of its wires of this kind: "control", or anything else."""
    sources = [
        source[0]
        for source, listener, kind in polymer.wires
        if listener == place and not isinstance(source, str) and (kind == "control") == (does == "control")
    ]
    return any(place in _heard_by(polymer, source) for source in sources)


def _heard_by(polymer, place):
    """Everything that this monomer hears, near or far, with itself."""
    line = [place]
    for one in line:
        line += [
            source[0]
            for source, listener, _ in polymer.wires
            if listener == one and not isinstance(source, str) and source[0] not in line
        ]
    return set(line)


def has_a_double_loop(polymer):
    """True for a switch that hears itself again twice: through its signal, and through its control."""
    return any(
        kind == "switch" and comes_back(polymer, place, "signal") and comes_back(polymer, place, "control")
        for place, kind in enumerate(polymer.kinds)
    )


def has_inhibition_in_a_loop(polymer):
    """True if a wire with a minus or a control is part of a loop, or if there's a turner, which has a minus inside."""
    if "turner" in polymer.kinds:
        return True
    return any(
        does != 1 and listener in _heard_by(polymer, source[0])
        for source, listener, does in polymer.wires
        if not isinstance(source, str)
    )
