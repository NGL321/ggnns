# From ±1 to any weight: the plan

Written on 25 December 2026, before anything was computed.

**Why this is a stream of its own.** All explorations so far look at the graph, with weights of 1 and -1. Before any weights are learned, we have to know which findings are about the graph, and which are only true at ±1.

**Question.** What does each polymer do if its weights are any numbers? What survives, what breaks, and what's new?

**Setting.** All 23,809 wirings of up to three monomers with their signs. Every wire with a sign gets a random size: off by up to 1%, 5% or 20%, or anything between 1/3 and 3. A control has no size, because a switch is on or off. The loop inside a keeper and the turn inside a turner are either exact or random as well.

**What is measured**

1. *Dials.* If a neuron's input is doubled and everyone who hears it listens half as hard, nothing changes. This is a known symmetry of such networks ([Path-SGD](https://arxiv.org/abs/1506.02617)). How many combinations of weights are left that really matter?
2. *Families.* The same tests as in the atlas, with strict switches. In what share of the draws does a polymer stay in its family?
3. *The long run.* Every setting of A and B is held for thousands of steps. Does the polymer come to rest, keep a rhythm, run away, or stay in bounds without ever repeating?
4. *Maps.* For polymers with one or two dials: which behavior is where, and where ±1 lies on the map.
5. *Earlier results.* The main statement of each exploration, tried again with random weights.

**What I expect**

1. At most three dials for each polymer, and none for a line.
2. ±1 lies where regions meet. A loop with a strength of exactly 1 holds, at 0.99 it fades, and at 1.01 it runs away. So memory in a loop breaks at once, while a keeper outside of any loop, a chooser and a clock survive.
3. Something new appears: slow fading, rhythms of other lengths, and chaos.

**What would prove it wrong.** Loops that keep holding when their weights are off, or no chaos in any polymer.

**Known before.** In networks where inhibition dominates, [Curto, Langdon and Morrison](https://arxiv.org/abs/1902.10270) found which graphs fix the resting states whatever the weights are, and called them robust motifs. That a loop has to be tuned to better than 1% to hold a value is an old problem for models of eye position ([Seung](https://doi.org/10.1073/pnas.93.23.13339), [Koulakov and others](https://doi.org/10.1038/nn893)).
