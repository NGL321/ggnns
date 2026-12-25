# Information and causality: the plan

Written on 25 December 2026, before anything was computed.

**Question.** What does a polymer know about the signals it has heard, how much does it have to keep for that, and which parts of the past make a difference?

**Setting.** Every neuron starts at 0. At each step, A and B are on or off, each by the toss of a fair coin. Nothing is sampled: every history up to a length is played once, so the numbers are exact. All 23,809 wirings of up to three monomers. Wirings with the same readout for every history (or the same after swapping A and B) count as one.

**What is measured**

1. *Memory needed.* Two histories are the same situation if no future can tell them apart by the readout. These are the causal states of [Crutchfield and Young](https://doi.org/10.1103/physrevlett.63.105), for machines with input as in [Barnett and Crutchfield](https://arxiv.org/abs/1412.2690). Measured: how many there are after t steps, their entropy in bits, and how both grow with t.
2. *What can be read off.* Mutual information between the readout and each single past signal.
3. *What makes a difference.* How often the readout changes if just one past signal is flipped. This is an intervention, not an observation. It's called influence, as in [Kahn, Kalai and Linial](https://doi.org/10.1109/sfcs.1988.21923).
4. *Alone or together.* How many bits of the readout A's history explains, how many B's does, and how many only both.
5. *Strength of a wire.* Bits lost when what a wire carries is replaced with an independent copy ([Janzing et al. 2013](https://doi.org/10.1214/13-aos1145)).
6. *Patterns.* Which combinations of these numbers occur, and which don't.

**Left out on purpose.** Families, shapes, eigenvalues and everything else from the first two experiments. They come back when the lenses are compared.
