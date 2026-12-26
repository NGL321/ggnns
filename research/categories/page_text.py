"""What the page shows: an example of every rule, and the parts that can be joined there.

RULES  (what it says, its name in rules.py, the polymer before, the polymer after, why)
PARTS  polymers for joining
"""

IN_A_ROW = {
    "name": "one switch with two controls",
    "kinds": ["switch", "relay", "relay"],
    "wires": [["A", 1, 1], ["B", 2, 1], [[1, 0], 0, 1], [[2, 0], 0, "control"], ["A", 0, "control"]],
}

RULES = [
    (
        "Work out what’s straight",
        None,
        "mixer(A, keeper(A))",
        "keeper(A)",
        (
            "Relays, mixers, keepers and turners only add, delay and repeat. That fits into one fraction for each signal. Two such "
            "parts mean the same exactly if their fractions are equal."
        ),
    ),
    (
        "What never opens says nothing",
        "drop-what-never-opens",
        "mixer(A, switch(B, on))",
        "relay(A)",
        "The steady push always shuts this switch.",
    ),
    (
        "Slide delays through a switch",
        "slide-delays",
        "switch(relay(A), relay(B))",
        "relay(switch(A, B))",
        "If everything reaches a switch late, it can just as well work early and speak late.",
    ),
    (
        "Two switches in a row are one",
        "join-switches-in-a-row",
        "switch(switch(A, B), A)",
        IN_A_ROW,
        "A single switch does the same with both controls, if they come at the right time.",
    ),
    (
        "A fixed tune needs no switch",
        "play-fixed-tunes",
        "switch(A, keeper(on))",
        "switch(A, relay(on))",
        (
            "Nothing that comes in can change what this keeper counts: 1, 2, 3 and so on. For a control, it only matters that it’s "
            "above 0."
        ),
    ),
    (
        "Cut what never matters",
        "cut-what-never-matters",
        "switch(A, mixer(↩switch, relay(A)))",
        "switch(A, relay(relay(A)))",
        "The control also hears the switch. But whenever the switch says something, the relay says the same.",
    ),
    (
        "Start the push early",
        "push-as-early-as-possible",
        "relay(switch(A, mixer(-on, ↩switch)))",
        "switch(relay(A), mixer(-on, ↩switch))",
        "If nobody notices when the steady push begins, it can begin at once.",
    ),
    (
        "What never shuts is a relay",
        "straighten-what-never-shuts",
        "switch(A, switch(on, relay(-on)))",
        "switch(A, relay(on))",
        "A control below 0 does nothing, so the inner switch is always open.",
    ),
    (
        "Subtract instead of shutting",
        "subtract-instead-of-shutting",
        "switch(on, switch(on, A))",
        "mixer(on, -switch(on, A))",
        "If a control is either 0 or as large as what it shuts, shutting is the same as subtracting.",
    ),
    (
        "Equal switches are one",
        "join-equal-switches",
        "switch(A, keeper(switch(A, ↩keeper)))",
        "switch(A, keeper(↩switch))",
        "Both switches hear the same, so they always say the same.",
    ),
    (
        "Look through an open switch",
        "look-through-open-switches",
        "switch(A, switch(B, switch(A, on)))",
        "switch(A, relay(B))",
        "It only cuts off what’s below 0, and a control doesn’t count below 0 anyway.",
    ),
]

PARTS = [
    "relay(A)",
    "relay(-A)",
    "mixer(A, B)",
    "mixer(A, -B)",
    "mixer(A, on)",
    "switch(A, B)",
    "switch(on, A)",
    "keeper(A)",
    "turner(A)",
    "mixer(A, -relay(A))",
    "switch(A, relay(B))",
    "relay(mixer(A, B))",
    "relay(switch(A, ↩relay))",
]

STARS = [
    "turner(switch(switch(A, 2nd of ↩turner), 2nd of ↩turner))",
    "mixer(A, switch(B, ↩mixer))",
    "switch(A, switch(B, ↩1st switch))",
]
