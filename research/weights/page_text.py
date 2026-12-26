"""The polymers that the page shows, and a few sentences about each.

DIALS  (polymer, what stays on, the sentences)
MAPS   (polymer, what stays on, where the reader starts, the sentences)
"""

DIALS = [
    (
        "switch(mixer(on, ↩switch), A)",
        "nothing",
        (
            "Between −1 and 1 it comes to rest. Above 1 it runs away. From −1 down it’s a clock with a rhythm of 4 steps. "
            "The three meet exactly at −1 and 1."
        ),
    ),
    (
        "relay(mixer(A, ↩relay))",
        "A",
        (
            "A loop without a switch. Only at exactly 1 does it count, and only at exactly −1 does it swing. Between them it comes "
            "to rest, and outside it runs away."
        ),
    ),
    (
        "mixer(A, -relay(A))",
        "A",
        (
            "A change detector. While A stays on, it should say nothing, and it does so only at exactly −1. At −0.9, a tenth of A "
            "is left."
        ),
    ),
    (
        "mixer(switch(A, ↩mixer), 1st of turner(↩mixer))",
        "A",
        "The dial sets the length of the rhythm: 6 steps around 1, and longer and longer toward 0 and toward 2.",
    ),
    (
        "switch(mixer(A, ↩switch), switch(↩1st switch, the same mixer))",
        "A",
        "Below −0.5, its rest splits into a rhythm of 5 steps, then 9, 13, 17 and so on. From −1 down, it’s a clock of 4 steps.",
    ),
    (
        "turner(mixer(1st of ↩turner, switch(A, 2nd of ↩turner)))",
        "A",
        (
            "A rhythm of 8 steps around 1, and of 6 below one half. Just below 0 it never repeats, although it stays within bounds. "
            "That’s chaos."
        ),
    ),
    (
        "mixer(on, -switch(keeper(↩mixer), A))",
        "nothing",
        "At exactly −1, −2 and −3 it keeps a rhythm, of 11, 16 and 21 steps. In between, it’s mostly chaos.",
    ),
    (
        "switch(on, mixer(-A, on))",
        "A",
        (
            "Open while A is on, and shut otherwise. That works for every strength from 0.5 to 1.5, and outside of that it fails at "
            "once. The slope can’t warn anyone, because it’s exactly zero everywhere."
        ),
    ),
]

MAPS = [
    (
        "mixer(mixer(A, ↩1st mixer), switch(on, ↩mixer))",
        "nothing",
        (-1.6, -1.2),
        (
            "All four golden points sit on a border. On this side of it there’s rest, or a rhythm. A step across, it runs away or "
            "never repeats."
        ),
    ),
    (
        "switch(mixer(↩switch, mixer(on, ↩switch)), A)",
        "nothing",
        (-1.8, 0.35),
        (
            "Between rest and running away, there’s a fan of rhythms. Each tongue has a length of its own, and longer ones sit "
            "between shorter ones."
        ),
    ),
    (
        "switch(A, mixer(↩switch, mixer(↩switch, ↩1st mixer)))",
        "A",
        (0.7, 0.9),
        (
            "The two mixers feed each other. On the outer border, their strengths multiply to 1 or −1. All four golden points are "
            "on it."
        ),
    ),
    (
        "mixer(A, switch(↩mixer, mixer(B, ↩1st mixer)))",
        "A",
        (1.6, 0.25),
        "Straight borders come from the level at which a control closes its switch, and bent ones from loops.",
    ),
    (
        "switch(mixer(A, mixer(↩switch, ↩1st mixer)), the same 2nd mixer)",
        "A",
        (-1.05, -0.5),
        "Along the left border there’s a strip of chaos, about a tenth wide. At exactly −1 it’s gone.",
    ),
    (
        "switch(A, mixer(↩switch, mixer(A, ↩switch)))",
        "A",
        (-1.7, -1.7),
        "Nothing ever runs away here, because both loops end in a control. It’s rest, or a rhythm of 3 to 6 steps.",
    ),
    (
        "mixer(A, mixer(↩1st mixer, relay(↩2nd mixer)))",
        "A",
        (0.5, -0.9),
        "Without a switch there are only two regions, rest and running away. A rhythm exists only on the border between them.",
    ),
]
