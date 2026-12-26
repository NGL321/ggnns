# From ±1 to any weight

**Where we are.** Up to three monomers can be joined in 23,809 ways. Several explorations look at them from different sides, and all of them give every wire a weight of 1 or −1.

**After the last experiment.** We know what these graphs can do. We don't know how much of that is about the graph, and how much is about ±1.

**Where we want to be.** Networks that learn their weights. For that, the weights have to be free to take any value, and it has to be clear which of them matter.

**What this experiment adds.** The same polymers and the same tests, with weights of any size. Then a first look at what learning would find.

The [plan](PLAN.md) was written before anything was computed. The [page](page/index.html) shows the results, and lets you turn the weights yourself.

## Settings

| Setting | Value | Why |
|---|---|---|
| Polymers | all 23,809 of up to three monomers, with their signs | |
| Weights | off by up to 1%, 5% or 20%, or anything from 1/3 to 3 times | every wire with a sign gets its own |
| Keepers and turners | exact inside, and in one more test off by up to 5% as well | a keeper is a memory by definition, but something has to build it |
| Switch | closes while its control is above 1/2 | with whole numbers, any level between 0 and 1 does the same |
| Draws | 16 of all weights for families and memory, 100 for the long run, 6 for the earlier statements | |
| Long run | each setting of A and B is held for 3,000 steps, then watched for 1,600 | rhythms of up to 400 steps can be told |
| Chaos | stays within bounds, never repeats, and small differences grow by more than 0.2% per step | |

## What came out

**1. Each monomer brings at most one number that counts.** Double what a neuron hears, and let everyone who listens to it listen half as hard: nobody else notices. This is a [known symmetry](https://arxiv.org/abs/1506.02617). So every neuron has a free choice of units, and what's left is one *dial* for each mixer. A switch that another monomer controls brings its level instead. Relays, keepers and turners bring nothing. On average, a polymer has 4.4 wires with a strength, but only 1.9 numbers that count. The number of dials is exactly the number of holes in the graph, if A, B and the steady push count as one place.

**2. Most of what we found is about the graph.** How often does a polymer stay in its family?

| Weights off by up to | 1% | 5% | 20% | 1/3 to 3 times |
|---|---|---|---|---|
| All | 92% | 88% | 85% | 75% |
| Combiners | 98% | 97% | 97% | 92% |
| Gates | 97% | 96% | 96% | 79% |
| Choosers | 97% | 95% | 92% | 57% |
| Clocks | 92% | 85% | 80% | 58% |
| Holders | 91% | 91% | 91% | 89% |
| Ringers | 88% | 81% | 79% | 63% |
| Echoes | 75% | 48% | 27% | 17% |
| Change detectors | 60% | 60% | 60% | 52% |

Echoes that never end need a loop of exactly 1, and change detectors need two routes that cancel. The latter fail softly: at 5%, 34% of them leave more than a hundredth of their peak. Holders only look safe because a keeper is exact. If its own loop is off by up to 5% too, 3% are left.

**3. An amount needs exact weights, a choice doesn't.** In 7,100 polymers, a tap leaves its mark for good with ±1. If the memory sits in a loop alone, an error of 1% ends it in every single draw: it fades or explodes. To keep an amount within 10% for T steps, the loop has to be exact to about 0.1/T. But `switch(A, switch(B, ↩1st switch))`, two switches that hold each other shut, still knows which one opened first with 20% off, in all of 200 draws. A shut switch says 0 however strong its wires are, so errors are wiped out at every step. That loops need such exact weights is an old problem in models of how the brain holds the eyes still ([Seung](https://doi.org/10.1073/pnas.93.23.13339)), and two-state units were proposed as a way out ([Koulakov and others](https://doi.org/10.1038/nn893)).

**4. ±1 is the most special choice there is.** With weights of 1 and −1, 20% of the polymers have a border between two behaviors within 2%. With other weights, it's 1.4%. With two dials it's 33% against 2%, and with three 50% against 2%. Of the 8,883 polymers with one dial, 6,683 do the same for every strength from 1/4 to 4. In the other 2,200, something changes at exactly 1 in 985, and at exactly 1/2, the level of a control, in 857.

**5. Something new appears: other rhythms, and chaos.** With ±1, every rhythm has 2 to 13 steps. With other weights, 183 different lengths turned up, up to 385. In 98 polymers, all with three monomers, at least one draw led to chaos. `switch(keeper(mixer(B, -↩switch)), A)` does it most often, in 43 of 100 draws. With ±1, chaos is impossible: all values are whole numbers, and if they stay within bounds, there are only finitely many, so they have to repeat.

**6. The earlier explorations, tried again**

| Found with ±1 | With any weights |
|---|---|
| Without a switch, eigenvalues tell what a tap leaves | Still true, in 98% to 99.9% of cases |
| Every hole has a delay and a sign | And a strength |
| A switch makes a polymer forget: with one, 17% remember something for good | Still true: 15% to 17%. Without one, it falls from 60% to 40% |
| Changing between calm networks makes nothing grow, unless there are four monomers | Almost. In at most 1 of 2,500 draws, the matrices would allow it with three |
| Many polymers are finite machines | 97% of the small readouts still round to the same whole numbers after 2,000 steps with 5% off, and 92% with 20% |
| One polymer can shuffle five states into any order | Still the same with 20% off in 99% of draws. Its switches keep wiping out errors |

**7. A first look at learning.** Everything about a polymer is right except for its one dial. Does the slope of the error lead back?

| Small steps downhill lead home | from 20% off | from anywhere between 1/4 and 4 |
|---|---|---|
| Without a switch | 100% | 89% |
| With a switch that's on or off | 62% | 58% |
| With a switch that closes smoothly around its level | 94% | 88% |

With an on/off switch, there are strengths in 30% of these polymers at which the answers are wrong and the slope is exactly zero. With a smooth one, it's 1%. Where the behavior changes, the error can jump. For recurrent networks of ReLU neurons, [Eisenmann and others](https://arxiv.org/abs/2310.17561) proved that some of these borders make gradients vanish or explode.

## What this means for learning weights

- Only the dials and the levels have to be learned. Everything else changes units.
- Amounts belong in keepers. A loop that has to learn to be exactly 1 has to hit a very narrow valley.
- A switch has to close smoothly while it learns, or at least pretend to.
- ±1 is a bad place to start: it sits on borders.

## Compared with the plan

All three expectations held. There are at most three dials, loops lose their memory at once, and chaos appears. One detail was wrong: I expected clocks to survive, but with weights from 1/3 to 3 only 58% of them stay clocks.

## What it can't do

- **Signals are still 0 or 1.** Weights are free, but A and B aren't.
- **Signs are kept.** A wire that excites never turns into one that inhibits, except on the maps and in the diagrams.
- **Rare things may be missing.** Chaos that needs a small region of weights can hide from 100 draws.
- **"Never repeats" is numerical.** It means no rhythm of up to 400 steps, and growing differences.
- **The growth in row four of the table above is about matrices.** For the one polymer of this kind that hears a signal, no pattern of A of up to 12 steps made it grow when it was run.
- **One dial at a time.** Learning all numbers at once is the next step, not this one.

The papers linked here were read as summaries or abstracts, not in full.

## Questions

1. Which switch should learn: one that closes smoothly, or one that's strict when it runs and only pretends to be smooth while it learns?
2. Is a polymer the graph alone, or the graph with its place on the map? The same wiring can rest, swing, run away or go chaotic.
3. Would brains and trained networks sit near these borders, or keep away from them?

## Files

Run everything from the top folder.

- `python -m research.weights.check` prints the numbers above (a few seconds).
- `write_table`, `write_dials`, `write_earlier` and `write_borders` write the tables (about 30 minutes together, on two cores), and `build_page` the page.
- `weighted.py` runs polymers with any weights (in C, in `fast/`), and `dials.py` finds the numbers that count.
- `kept.py` puts them through the tests of the atlas, `lasting.py` looks at what's left of a tap, and `long_run.py` at what happens in the end.
- `walls.py` turns one dial and finds borders, and `maps.py` turns two.
- `earlier.py` has the statements of the other explorations, and `learning.py` the slope of the error.
- `summary.py` counts what's in the tables, and `page_text.py` has the polymers that the page shows.
