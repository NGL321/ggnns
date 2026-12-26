# Polymers as machines

**Where we are.** Up to three monomers can be joined in 23,809 ways. They look very different, but many of them do the same.

**After the last experiment.** What's hard about a polymer with switches is when they open and close. That's a sequence of yes and no, and sequences are what automata theory is about.

**Where we want to be.** A list of what small polymers can do that doesn't depend on how they're drawn, and the smallest parts that all of it is made of.

**What this experiment adds.** At every step, a polymer hears nothing, A, B or both, and answers. That makes it a machine with states. What's the smallest machine that does the same, and what is it made of? The guess was that the five monomers play the role that prime numbers play for whole numbers.

The [plan](PLAN.md) was written before anything was computed. The [page](page/index.html) shows the results, and [polymers.csv](tables/polymers.csv) lists the machine of every polymer.

## Settings

| Setting | Value | Why |
|---|---|---|
| Polymers | all 23,809 of up to three monomers | |
| Signals | A and B are on or off, so there are four settings | |
| Start | every neuron at 0 | as in the other experiments |
| Switch | on or off: a control above 0 shuts it, and any other does nothing | |
| Same state | no future tells them apart | gives the smallest machine |
| Finite, proved | all neurons together take at most 20,000 different values | then nothing is left to tests |
| Finite, tested | right about 300 words of 700 steps and 8 words of 3,000 steps | a wrong machine learns the future that it missed |
| No end | more than 1,000 states, or new ones even after 60 steps | |

## What came out

**1. Most are finite machines, and most of those are the same.** 14,201 of the 23,809 have a fixed number of states. 12,974 of them are proved and 1,227 tested. There are just 2,728 different machines, if it doesn't matter what's said in a state and which signal is called A. 3,397 never say anything new, and 1,396 are a plain delay.

**2. The parts.** [Krohn and Rhodes](https://doi.org/10.1090/s0002-9947-1965-0188316-1) proved in 1965 that every finite machine is a cascade of flip-flops and of machines that only move states around, and that simple groups are enough for the latter.

| | Without a switch | With a switch |
|---|---|---|
| Forgets everything after a few steps (at most 5) | 1,903 | 8,341 |
| Holds something | 0 | 481 |
| Turns in circles | 249 | 3,215 |
| Has a part that can't be split into circles | 0 | 12 |
| Never runs out of states | 5,758 | 3,850 |

**3. Without a switch, nothing can be held on command.** A finite one forgets everything after at most 4 steps. If it turns in a circle, it does so on its own: its state only depends on the time and on the last two signals.

**4. The guess was wrong: the monomers aren't the primes.** On their own, a relay, a mixer and a switch forget everything after one step. A keeper and a turner aren't finite. Flip-flops and circles only come from loops. In 98% of the polymers with circles, a loop has a minus or a control in it, or a turner, which has a minus inside.

| Part | Smallest polymer | Polymers |
|---|---|---|
| Flip-flop | `switch(A, keeper(A))` | 481 |
| Circle of 2 | `relay(switch(A, ↩relay))` | 3,236 |
| Circle of 3 | `switch(A, relay(relay(↩switch)))` | 895 |
| Circle of 5 | `mixer(-A, switch(on, keeper(↩mixer)))` | 186 |
| Circle of 7 | `mixer(-A, switch(mixer(-↩1st mixer, ↩switch), ↩mixer))` | 3 |
| All even reorderings of 5 states | `mixer(-A, switch(mixer(B, -↩1st mixer), ↩mixer))` | 12 |
| The same for 6, 7 and 8 states | `mixer(A, -2nd of turner(switch(↩mixer, 2nd of ↩turner)))` | 3 |

**5. Twelve small polymers can't be taken apart into circles.** Take `turner(switch(switch(A, 2nd of ↩turner), 2nd of ↩turner))`, with 14 states. Five copies in five different states that hear the same signal can be put into all 120 orders. It takes 15 steps to pass everyone on, 34 to swap just two, and at most 86 for any order. `turner(switch(mixer(A, -2nd of ↩turner), 2nd of ↩turner))` does that with eight states, in all 40,320 orders. This matters, because a machine with such a part can work out any logical formula if it's fed the right word ([Barrington](https://doi.org/10.1016/0022-0000%2889%2990037-8)), and a transformer of fixed depth can't take a shortcut around it unless two complexity classes are the same that most people think aren't ([Liu and others](https://arxiv.org/abs/2210.10749)). All twelve have a switch that hears itself twice, through its signal and through its control. But 1,710 polymers have that.

**6. In slow motion, most are logic gates.** If every setting stays until nothing changes, 11,396 of the finite ones only depend on what comes in now. All 12 kinds of gates for two signals turn up. 2,219 tick while some signal is held, and 586 still know something about earlier signals.

**7. The others count.** For 1,731, the number of states grows like t, for 4,279 like t², for 1,037 like t³, and for 345 like t⁴ or faster. That tells how counters are stacked: a keeper gives 1, a turner 2, and a keeper that adds up what another one counts gives 1 + 2 = 3. For 2,129, it grows by a constant factor per step, so nearly every past leaves a trace of its own. 87 grow so slowly that it isn't clear whether they end.

## Not as planned

The plan asked which of the 256 machines with two states are polymers. But a loop of two monomers holds something different at even and odd steps, so that question misses most of what's held. Slow motion took its place.

## What it can't do

- **"Tested" isn't proved.** Three polymers looked finite with 66 states for 700 steps. A run of 3,000 steps showed that they aren't.
- **On and off only.** If any numbers come in as A and B, most machines are endless.
- **How deep a cascade has to be** wasn't measured. The parts are known, but not the shortest way to stack them.

The papers linked here were read as summaries or abstracts, not in full.

## Questions

1. Two polymers with the same machine do the same, however different they look. Is that the right meaning of "the same family"?
2. Should flip-flops and circles have a name of their own among the building blocks, as the smallest useful polymers?
3. What makes the twelve hard ones hard?

## Files

Run everything from the top folder.

- `python -m research.automata.check` prints the numbers above (about two minutes).
- `python -m research.automata.write_table` writes `tables/polymers.csv` (about 40 minutes on two cores), and `build_page` the page.
- `machine.py` finds the smallest machine (in C, in `fast/`), and `long_test.py` runs it next to the polymer for 3,000 steps.
- `groups.py` finds resets, holds, circles and what can't be split. `shuffle.py` finds the shortest words that put states in any order.
- `slow.py` looks at a machine in slow motion, `growth.py` at how fast states come up, and `loops.py` at the wiring.
- `summary.py` counts what's in the table.
