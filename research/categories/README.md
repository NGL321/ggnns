# Redrawing polymers

**Where we are.** A polymer is a picture, and what it does is its meaning. There are 23,809 pictures of up to three monomers.

**After the last experiment.** Many of them do the same, but the only way to find out was to run them.

**Where we want to be.** Rules for building: which pictures can stand in for each other, and what can be counted on when parts are joined to something larger.

**What this experiment adds.** Category theory was made for this. It looks at pictures that can be glued together, and asks what stays the same. So here are the meanings, a list of rules that redraw one picture into another, and a test of what survives joining.

The [plan](PLAN.md) was written before anything was computed. The [page](page/index.html) shows the results, [polymers.csv](tables/polymers.csv) has the meaning and the simplest picture of every polymer, and [survives.csv](tables/survives.csv) what survives.

## Settings

| Setting | Value | Why |
|---|---|---|
| Polymers | all 23,809 of up to three monomers | |
| Start | every neuron at 0 | as in the other experiments |
| Switch | on or off: a control above 0 shuts it, and any other does nothing | |
| Same meaning | the same readout at every step of 600 runs of 44 steps with random numbers | inside something larger, any number can come in |
| Simplest picture | the rules are applied until none fits any more | |
| Conditions of the rules | "never opens" and the like are tried with 240 random runs, not proved | the result is compared with the meanings, so a wrong step would show |
| Properties | random runs of 44 steps, held signals for 1,500, and rhythms for 1,200 | |

## What came out

**1. There are 13,088 meanings.** 10,721 of the 23,809 polymers only repeat what a simpler one already says. If A and B are only on or off, 9,408 meanings are left, and with whole numbers 12,833. 2,738 polymers never say anything.

**2. Twelve rules explain 99.0% of the repeats.** The first one works out everything that's straight. Relays, mixers, keepers and turners only add, delay and repeat, so between two switches, everything fits into one fraction for each signal. A keeper is z/(1 − z), where z means one step later, and a turner is z/(1 + z²). Without switches, this is known to be all that's needed ([Bonchi, Sobociński and Zanasi](https://doi.org/10.1145/2676726.2676993), [Baez and Erbele](https://doi.org/10.70930/tac/d5nq5dv8)), and it explains 46% of the repeats here. The other eleven are about switches:

| Rule | Example | Polymers |
|---|---|---|
| What never opens says nothing | `mixer(A, switch(B, on))` = `relay(A)` | 4,716 |
| Slide delays through a switch | `switch(relay(A), relay(B))` = `relay(switch(A, B))` | 4,441 |
| Two switches in a row are one with both controls | `switch(switch(A, B), A)` | 2,272 |
| A fixed tune needs no switch | `switch(A, keeper(on))` = `switch(A, relay(on))` | 714 |
| Cut what never matters | `switch(A, mixer(↩switch, relay(A)))` = `switch(A, relay(relay(A)))` | 658 |
| Start the steady push early if nobody notices | `relay(switch(A, mixer(-on, ↩switch)))` = `switch(relay(A), mixer(-on, ↩switch))` | 397 |
| What never shuts is a relay | `switch(A, switch(on, relay(-on)))` = `switch(A, relay(on))` | 304 |
| Subtract instead of shutting | `switch(on, switch(on, A))` = `mixer(on, -switch(on, A))` | 239 |
| Equal switches are one | `switch(A, keeper(switch(A, ↩keeper)))` = `switch(A, keeper(↩switch))` | 110 |
| Look through an open switch | `switch(A, switch(B, switch(A, on)))` = `switch(A, relay(B))` | 33 |
| Twice the signal, twice the answer | | 2 |

No two polymers with different meanings end up at the same picture. 86 meanings still have more than one simplest picture, so at least one rule is missing.

**3. Joining keeps everything, until a loop closes.** In how many cases does the whole lose a property that every part has?

| Property | One feeds the other | Both are added | One hears itself |
|---|---|---|---|
| Adds up: for a sum of signals, it says the sum | never | never | never |
| Scales: three times the signal, three times the answer | never | never | never |
| Doesn't know the time: later in, later out | never | never | never |
| Never turns around: more in, never less out | never | never | never |
| Stays above 0 if everything that comes in does | never | never | never |
| Forgets what came before | never | never | 52% |
| Settles if nothing changes any more | never | never | 48% |
| Stays within bounds | never | never | 25% |

There's a simple reason. Unrolled in time, a loop is a chain without an end. The first five hold at every step, so they survive an endless chain, too. The last three are about what happens in the end. So if a network runs away, starts to swing or remembers for good, and none of its parts do, there has to be a loop. `mixer(A, B)` that hears itself is the simplest case for all three.

What's lost can come back: a keeper never forgets, but with `mixer(A, -relay(A))` behind it, the whole does.

**4. Parts can be swapped, if they mean the same for any numbers.** 3,715 times, a part was replaced by another one with the same meaning inside something larger. The whole never changed. If parts only had to agree for on and off, 270 of 5,704 swaps changed the whole. `mixer(-A, on)` and `switch(on, A)` both say "not A", but behind a keeper, which counts, they part ways.

## Compared with the plan

The guess was that fewer than ten rules explain more than 99% of all pairs. It took twelve for 99.0%, though one of them was needed only twice.

## What it can't do

- **It's tested, not proved.** The same readout in 26,400 steps of random numbers is strong evidence, no more. The same goes for "never" in the table, although each of these is easy to prove by hand.
- **The rules aren't complete.** 86 meanings are left over.
- **Weights are 1 and −1.** Sliding delays and joining switches should work for any weights, but the rules that ask what never happens depend on them.
- **One output.** A polymer has a single readout here, so parts are never joined by two wires that carry different things.

The papers linked here were read as summaries or abstracts, not in full.

## Questions

1. Should polymers with the same meaning count as one? Then there are 13,088 of them, not 23,809.
2. Which rule is missing for the last 86 meanings?
3. Which loops keep what they have? If a loop only comes back as a control, bounds are kept in all but 9 of 2,538 cases.

## Files

Run everything from the top folder.

- `python -m research.categories.check` prints the numbers above (about a minute).
- `write_table` writes `tables/polymers.csv` (about a minute), `write_survival` writes `tables/survives.csv` (about four minutes), and `build_page` the page.
- `rational.py` calculates with fractions in z, and `net.py` turns a polymer into switches with straight wires between them.
- `sketch.py` is a picture that can be redrawn, `rules.py` has the rules, and `simplify.py` applies them. `trial.py` tries what never happens, and `tune.py` finds straight wires for a fixed tune.
- `meaning.py` compares what polymers say.
- `joining.py` joins them, `properties.py` tests properties, `survives.py` puts both together, and `exchange.py` swaps parts.
- `formula.py` writes a picture as a formula, `summary.py` counts, and `page_text.py` has the examples on the page.
