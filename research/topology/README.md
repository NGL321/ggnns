# The holes of simple polymers

**Where we are.** Every polymer of up to three monomers is a drawing: points with wires between them. Many drawings do the same thing, and nobody has asked yet what they have in common as shapes.

**After the last experiment.** This exploration starts from the raw list of polymers, on purpose. The families and the eigenvectors of the first two experiments aren't used, so that this view can't be colored by them.

**Where we want to be.** Able to look at the shape of a network and say what it can and can't do, whatever its size.

**What this experiment adds.** Each polymer is shortened as far as it goes. What's left are its holes, and each hole has just two numbers: how many steps it takes to go round, and whether things come back upside down.

The [plan](PLAN.md) was written before anything was computed. The [page](page/index.html) shows the results, and [types.csv](tables/types.csv) lists all 9,861 types.

## Settings

| Setting | Value | Why |
|---|---|---|
| Points | neurons, A, B and the steady push | a turner is two neurons |
| Wires | one step each, sign 1 or -1 | as in the rest of the project |
| Merging | a neuron that only adds, if one wire comes in or one goes out | that never changes what the readout says |
| Same type | differ only by moving neurons in time, turning them over, or swapping A and B | a switch can't be turned over |
| Sign of a control | a flip | more control means less output |
| Held signals for resting states | 240 random pairs between -2 and 2 | none of them sits right on a border |

## What came out

**1. Shortening changes nothing.** 3,000 of 3,000 sampled polymers say exactly the same as their shortened drawing, for random whole-number signals.

**2. Without a switch, 7,894 polymers are of 1,119 types.** Four types have no hole (648 polymers), 84 have one (2,298), 511 have two (3,689) and 520 have three (1,259). With a switch, 15,881 polymers are of 8,742 types, because a switch can't be merged or turned over. In 34 polymers, nothing ever reaches the readout.

**3. One hole, two numbers.** Going round a hole adds up to a delay d and a sign s.

| | Loop: the arrows go round | Two routes: the arrows meet |
|---|---|---|
| Does | keeps any pattern that repeats after d steps, times s | says nothing for any pattern that repeats after d steps, times -s |
| Occurs with d = | 1 (only +), 2, 3, 4 | 0 (only +), 1, 2, 3 |
| Holds for | 1,541 of 1,541 polymers | 548 of 548. In 209 more, only the steady push takes both routes |

So a loop keeps exactly what two routes with the opposite sign can't see. A keeper is a plain ring of one step, and a turner is a twisted ring of two steps.

**4. Holding and piling up are the same property.** The number of values that a polymer without a switch can hold equals the number of steady pushes that it can't absorb: 0 in 5,776 polymers, 1 in 2,124 and 2 in 10.

**5. Loops that are apart pile up, and loops that share a neuron run away.** Without a switch, none of the 781 polymers with separate loops runs away. Of the 1,499 with exactly two linked loops, 1,265 do. The others are of two kinds: equally long loops with opposite signs cancel (121), and a twisted loop that is twice as long as the other settles on a rhythm that neither has alone (113).

**6. Resting states come and go in pairs.** For polymers with a switch in which nothing can slide without a push, the number of resting states changes only by two: 1 and 3 (410 polymers), 0 and 2 (1,016), or it never changes. In 26 more, two of them lie on top of each other for a whole range of signals. All 1,726 polymers with more than one resting state have a loop that flips an even number of times. For continuous time, [Soulé](https://arxiv.org/abs/q-bio/0403033) proved that this must be so.

**7. The usual tools see little.** Of the 19,177 polymers with a loop, directed cliques find a hole in 16,256 and [path homology](https://arxiv.org/abs/1207.2834) in 5,038. The first has no place for a neuron that hears itself, and the second fills in two neurons that push each other.

## What it can't do

- **Clocks.** They have a resting state and never reach it, so neither the holes nor the surface of resting states tell them apart from a polymer that settles.
- **Switches in general.** A closed switch opens every hole that runs through it. That isn't counted here yet.
- **Other weights.** Delay and sign stay the same for all weights. Whether two routes cancel exactly doesn't.

## Questions

1. Real weights make a ring leak. Is that a third number, next to delay and sign?
2. Trained networks are full of linked loops. What keeps them from running away?
3. Can you tell from the drawing which memories a polymer can forget?
4. Are the holes that cross the border of a block the right notion of a joint between superstructures?

## Files

Run everything from the top folder.

- `python -m research.topology.check` checks all statements above (10 seconds).
- `python -m research.topology.write_tables` writes `tables/types.csv`.
- `python -m research.topology.build_page` writes the page.
- `drawing.py`, `shorten.py` and `standard_form.py` turn a polymer into its type. `holes.py` reads the holes off it, and `growth.py` says what linked loops do.
- `resting.py` finds resting states, and `usual_tools.py` has path homology and directed cliques.
- `run_drawing.py` and `responses.py` run things, to check the rest.
