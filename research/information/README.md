# What simple polymers know

**Where we are.** Every polymer of up to three monomers is a small machine that hears A and B. We know what they're made of, but not what they keep of what they hear.

**After the last experiment.** This exploration starts from the raw list of polymers, on purpose. Families, eigenvectors and shapes from the other experiments aren't used, so that this view can't be colored by them.

**Where we want to be.** Able to say of any network how much it has to keep, which part of its past makes a difference, and what it knows only from several signals together.

**What this experiment adds.** Those three numbers for every polymer, exactly where that's possible.

The [plan](PLAN.md) was written before anything was computed. The [page](page/index.html) shows the results, and [polymers.csv](tables/polymers.csv) has all 9,073 distinct polymers.

## Settings

| Setting | Value | Why |
|---|---|---|
| Signals | A and B, each a fair coin at every step | no signal is favored, and no history either |
| Start | every neuron at 0 | as in the other experiments |
| Switch | on or off: a control above 0 closes it, and any other does nothing | with the weight of -20 of the first two experiments, a control below 0 opens its switch further, and values explode that shouldn't |
| Readouts | all 65,536 histories of 8 steps | exact |
| Situations | up to 20 steps, 40 in close cases | told apart by all futures of up to 5 steps, and 76 of 32 steps that push counters as far as they go |
| Flips | 1,000 random histories of 20 steps | right to about 3 points |
| Same polymer | the same readout for every history, maybe with A and B swapped | 23,809 wirings say 9,073 different things |

## What came out

**1. Five ways to remember.** They differ in how the bits to keep grow with time.

| Kind | Without a switch | With a switch | What it means |
|---|---|---|---|
| Window | 883 | 1,110 | a signal matters for at most 4 steps |
| Modes | 0 | 1,746 | a fixed number of situations (2 to 126), and no limit on how long a signal can matter |
| Since a reset | 0 | 488 | ever more situations, but the bits level off |
| Tally | 1,871 | 1,756 | the bits grow like the logarithm of time |
| Recording | 925 | 264 | the bits grow steadily |

In 30 more, no signal ever matters.

**2. Without a switch, it's all or nothing.** Flipping a past signal then changes the readout always or never. With whole-number weights, only a switch lets a polymer forget bit by bit.

**3. What matters most:** the latest signals in 4,202 polymers, all alike in 4,439, and the first ones in 136. Those 136 all have a switch. In 296, nothing matters any more after 20 steps.

**4. Making a difference isn't being readable.** In a keeper, every one of 8 past signals changes the count, and each tells 0.1 bits about it. In 25 polymers, all with a switch, a signal changes the readout and tells nothing at all about it.

**5. Alone or together.** Of 3,771 polymers that hear both signals, exactly one can't be explained by either alone: `mixer(switch(A, B), switch(B, A))`, which says "one or the other, but not both".

**6. Polymers keep about twice what they say.** After 8 steps, the readout has a median of 37 to 50% of the bits that are kept, depending on the kind.

**7. Strength of wires.** Everything gets through except at a switch. There, a median of 50% of what the signal carries gets through, and 35% of what the control carries. No further pattern.

## What it can't do

- **Rhythms without a signal.** Nothing has to be known for them.
- **Noise.** Everything is exact here, so tiny differences count as much as large ones.
- **Close cases.** 12 polymers lie between leveling off and counting slowly. They're sorted by one threshold (0.09 bits in the last 12 of 40 steps).
- **Other signals.** Rare or connected signals would give other bits.

## Questions

1. Only switches let go bit by bit. Is that what they're for?
2. "What came first decides" looks like a decision. Is it a building block?
3. Is the half that's kept and not said waste, or what makes the next answer possible?

## Files

Run everything from the top folder.

- `python -m research.information.check` checks all statements above against the table (1 second), and `write_table` measures everything again (10 minutes).
- `python -m research.information.build_page` writes the page.
- `measures.py` has the measures, and `fast/` does the work in C: `readouts.h` plays all histories, `situations.h` finds situations, and `effects.h` flips signals and swaps what wires carry.
- `memory.py` names the kind of memory, `past.py` the part of the past that matters most, and `explode.py` finds values that grow without end.
