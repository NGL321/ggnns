"""The same as `film`, wire by wire in plain Python. It's slow, and it's there to check the fast version."""

HALFWAY = 0.5


def film_by_hand(polymer, weights, world, pushes, kicks):
    """What the world shows after each step."""
    now = [
        [0.0, 0.0] for _ in polymer.kinds
    ]  # what each monomer says at its two outputs. Only a turner uses the second
    first, second, readings = 0.0, 0.0, []
    for push, kick in zip(pushes, kicks):
        first += kick
        reading = world.shown[0] * first + world.shown[1] * second
        said = _next(polymer, weights, now, reading)
        push = push + now[0][0]
        first, second = (
            world.moves[0][0] * first + world.moves[0][1] * second + world.pushed[0] * push,
            world.moves[1][0] * first + world.moves[1][1] * second + world.pushed[1] * push,
        )
        now = said
        readings.append(world.shown[0] * first + world.shown[1] * second)
    return readings


def _next(polymer, weights, now, reading):
    said = []
    for monomer, kind in enumerate(polymer.kinds):
        heard, closed = 0.0, False
        for (source, listener, does), weight in zip(polymer.wires, weights):
            if listener == monomer:
                value = (
                    {"A": reading, "B": 0.0, "on": 1.0}[source]
                    if isinstance(source, str)
                    else now[source[0]][source[1]]
                )
                if does == "control":
                    closed = value > HALFWAY
                else:
                    heard += weight * value
        if kind == "keeper":
            heard += now[monomer][0]
        if kind == "turner":
            heard -= now[monomer][1]
        if kind == "switch":
            heard = 0.0 if closed else max(0.0, heard)
        said.append([heard, now[monomer][0] if kind == "turner" else 0.0])
    return said
