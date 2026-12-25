"""How the ports of one level continue in the next."""


def find_port_rules(steps):
    """What every port is made of, or None if the levels don't agree.

    A wire can go through several levels at once, if it does so in the same way each time: "to my
    own row y, and to the same port of my first hole". Every hole has the same shape inside, so a
    port that is used at one of them exists at all of them.

    Returns {port: ([(place in the order, the rest of the path)], {hole number: port})}.
    """
    options = {}
    for step, inner in zip(steps, steps[1:]):
        for port, (_, paths) in step.ports.items():
            own, deeper = inner.split(paths)
            matches = {
                number: {name for name, (_, inside) in inner.ports.items() if inside == rest}
                for number, rest in deeper.items()
            }
            if port in options:
                known_own, known = options[port]
                if known_own != own or known.keys() != matches.keys():
                    return None
                matches = {number: names & known[number] for number, names in matches.items()}
            if not all(matches.values()):
                return None
            options[port] = own, matches
    return {
        port: (sorted(own), {number: port if port in names else min(names) for number, names in matches.items()})
        for port, (own, matches) in options.items()
    }
