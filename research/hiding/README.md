# Hide and seek

**Where we are.** We know what small polymers do. The next goal is to take trained networks apart into parts that have a name, with a smaller network as the proof that they're the right ones.

**After the last experiment.** The weights stream showed which weights of a small polymer matter, and which ones only set units. But our parser only finds blocks that repeat exactly, and it doesn't look at weights at all. In a dense network, it would find nothing.

**Where we want to be.** A search that gets a large network and brings back its parts.

**What this experiment adds.** A test of such a search, before it meets a network that nobody understands. We hide parts that we know, in four ways, and see when they can still be found.

The [plan](PLAN.md) was written before anything was computed. The [page](page/index.html) lets you hide some yourself.

## Settings

| Setting | Value | Why |
|---|---|---|
| Straight parts | the 6,003 polymers of up to three monomers without a switch that say something and don't run away | their neurons carry amounts, and 4,394 of them hold one for good |
| On/off parts | the 879 with switches in which every neuron only ever says 0 or 1 | a neuron is on if what it hears adds up to more than ½. The plan said 1,665, but some of those have neurons that are never on, or that nobody needs |
| It works | the large network says what the part alone would say, within 10%, on random signals | for an on/off part, that's at most 1 wrong step for every 100 in which it says something |
| It's found | all wires of the part come back with their signs, and no others | so it can be looked up by name |
| It's proven | the small network that was found says the same as the large one, within 10% | |

The search is told how each neuron responds, where signals come in, and where the answer is read.

## What came out

**1. Clutter breaks a network before it hides anything.** The part sits among N neurons, with small random weights between all of them. How strong can these be, compared with a wire of the part, until half of all parts are lost?

| Neurons | 30 | 100 | 300 | 1,000 | 3,000 |
|---|---|---|---|---|---|
| The part is found up to | 16% | 16% | 16% | 15% | 15% |
| On/off parts still work up to | 13% | 10% | 8% | 7% | 7% |
| Parts that pass amounts on, up to | 3.3% | 3.2% | 2.8% | 2.2% | 1.7% |
| Parts that hold amounts, up to | 0.5% | 0.5% | 0.6% | 0.5% | 0.6% |

There's a simple reason. The loudest of all N² random weights is only about 2√(ln N) times as strong as usual, which [hardly grows](https://doi.org/10.1093/biomet/81.3.425) with N: 5 times for 1,000 neurons, 7 for 100,000. But every neuron hears N of them at once, and [together](https://doi.org/10.1103/physrevlett.61.259) they grow like √N. So in 14,762 cluttered networks of 100 neurons or more that still worked, the part was found every time. Parts that hold an amount break first, whatever the size: if the weight of a loop is off by half a percent, what it holds is off by about a quarter after 50 steps.

The units have to be undone first. Every neuron hears and speaks in units of its own here, up to ten times larger or smaller. A search that only looks for large weights never finds the part in more than 18% of the networks, however little clutter there is.

**2. Copies help, if there are enough of them.** The part is a loop, rolled out into layers of 16 neurons. Each layer has its neurons in another order, and errors of its own. The search lines the layers up and takes their average.

| Layers | 1 | 4 | 8 | 16 | 32 | 64 |
|---|---|---|---|---|---|---|
| The loop is found up to | 16% | 17% | 28% | 32% | 35% | 38% |
| On/off parts still work up to | 13% | 15% | 13% | 13% | 12% | 13% |
| Parts that pass amounts on, up to | 3.3% | 3.5% | 3.3% | 3.4% | 3.5% | 3% |
| Parts that hold amounts, up to | 0.5% | 3.1% | 2.7% | 2% | 1.1% | 1% |

Two layers aren't enough. In 49% of the networks that worked, the search came back with another loop, or with none. With 4 layers it's 17%, and from 8 on it's 1%. The average also tells whether there's a loop at all: if all layers are nearly the same, it explains 99% of all weights, and if they have nothing to do with each other, 39% at most. That's the better test. A loop says the same at the end as unrelated layers in 3.1% of all cases.

**3. A disguise hides the wires, but not what they do.** All 6,003 straight parts, in turned coordinates:

| | The same wires come back |
|---|---|
| Round all weights | 5% |
| Turn it until all sizes add up to as little as possible | 84% |
| Look up what it does: the echo of a single tap | 100%, but as a group of parts that do the same |

In another 15% of all cases, the simplest view had even simpler wires than the part that was hidden. The 6,003 parts only do 2,859 different things. So for a straight part, "which wires does it really have?" has no answer. What it does is [all that's fixed](https://doi.org/10.1137/0301010).

An on/off neuron can't be turned, because its bend only works along its own axis. If straight coordinates between two bends are turned, that cancels out in the matrix from one bend to the next.

**4. Sharing can hide a part, if there are few neurons.** Many on/off parts in one network, each with an A and a B of its own.

*They share a cable.* 1,000 neurons talk through fewer wires, each in a direction of its own. From neuron to neuron, the overlaps are only clutter. With 100 wires, the search finds all parts. It takes more than 600 until most of them work.

*They share neurons.* A team of 10 plays each neuron of a part, and every neuron is in several teams. How many of the parts that still work are found?

| Teams that each neuron is in | ½ | 1 | 2 | 3 | 4 | 6 | 8 |
|---|---|---|---|---|---|---|---|
| 300 neurons | 98% | 97% | 92% | 76% | 56% | too few work | too few work |
| 1,000 neurons | 98% | 95% | 98% | 96% | 93% | 88% | 62% |
| 3,000 neurons | 96% | 97% | 95% | 96% | 96% | 95% | 94% |

Neurons of one team hear the same neurons, and are heard by the same ones. So the weights alone give them away, until too many teams look alike by accident. In larger networks that takes more sharing, because two teams hardly ever meet twice. A few parts are missed even without any sharing. In those, two neurons hear and are heard alike.

Watching the network at work, and grouping neurons that are on at the same time, found fewer parts than the weights did, in all but the most crowded networks. The table counts what either of the two finds.

## Compared with the plan

1. *Clutter hides nothing.* Right, but in large networks, on/off parts break at about half the clutter that hides them, and not at about the same.
2. *Repetition helps, until the copies can't be lined up any more.* Right. But it levels off early: 64 copies allow for 2.4 times as much clutter as one, and not 8 times.
3. *Turned parts can be named by what they do, and the simplest view gives the wires back in more than half of all cases.* Right.
4. *It takes a look at the neurons at work to tell crowded teams apart.* Wrong. The weights are better at it.
5. *What would prove it wrong: a network that still works, in which none of the searches finds the part.* That happened, with fewer than 8 layers and with shared neurons. With 300 neurons in 4 teams each, the search misses 44% of the parts that work. With 3,000 neurons in 8 teams each, it's 6%.

The shared cable wasn't in the plan. It was added because that's what a transformer has between its layers.

## What this means for trained networks

- If the small weights of a trained network were only clutter, a cut in the right units would show its parts. If it doesn't, something else hides them.
- Look from bend to bend, and never at the coordinates of the stream in between. For transformers, Elhage and others call these [virtual weights](https://transformer-circuits.pub/2021/framework/index.html).
- Line up the layers, and see how much of them a single one explains. That's a test for loops that were rolled out.
- Group neurons by who they hear and who hears them, and let groups overlap. The parser does that so far only if every neuron is in one group.
- The proof has to come last. In a lot of clutter, the search still finds the part, although it's no longer what the network does.

## What it can't do

- Everything was hidden by hand. What training does may look like none of this. Small weights of a trained network, for example, aren't random, and may well do something together.
- One way of hiding at a time.
- Neurons are straight or on/off. In language models they bend and still carry amounts.
- The simplest view was only tried on parts of up to six neurons. A stream has thousands of coordinates.
- These are the simplest searches that seemed to make sense. A better one may find more, above all where neurons are shared.

## Open questions

1. How does training hide a part? A network could learn the job of a part that we know, and then we look for it.
2. Do the searches work together if all four are at play at once?
3. Do they work for neurons that bend and carry amounts?

## Related work

Read as summaries or abstracts, not in full. Lining up networks: [Ainsworth and others](https://arxiv.org/abs/2209.04836). Averaging many copies that lie differently: [Sigworth](https://doi.org/10.1006/jsbi.1998.4014), for pictures of proteins. Turning to the simplest view: [Kaiser](https://doi.org/10.1007/bf02289233), for factors in psychology. More features than neurons: [Elhage and others](https://arxiv.org/abs/2209.10652). Teams that overlap: [Willshaw and others](https://doi.org/10.1038/222960a0), and in recordings from the brain [Russo and Durstewitz](https://doi.org/10.7554/eLife.19428). Counting small wirings that are more frequent than by chance: [Milo and others](https://doi.org/10.1126/science.298.5594.824).

## Files

| | |
|---|---|
| `part.py`, `parts.py`, `kinds.py` | what gets hidden |
| `signals.py`, `running.py` | random signals, and what a network says to them |
| `clutter.py`, `units.py`, `cut.py`, `routes.py` | clutter, and the cut that undoes it |
| `repetition.py`, `line_up.py` | layers, and how to fold them |
| `turning.py`, `sparsest.py`, `meaning.py`, `same_wiring.py` | turned coordinates, the simplest view, what a part does, and whether two drawings show the same wires |
| `crowd.py`, `cable.py`, `teams.py`, `at_work.py` | many parts that share a cable or neurons |
| `together.py`, `search_teams.py` | find the teams, and the parts that they play |
| `write_*.py`, `csv_table.py` | write the tables, in about an hour on two cores |
| `summary.py`, `check.py` | the numbers of this text. `python -m research.hiding.check` prints them |
| `page_text.py`, `build_page.py` | the page |
