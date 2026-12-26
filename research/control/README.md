# Polymers as controllers: a model inside

**Where we are.** Up to three monomers can be joined in 23,809 ways, and weights can have any size now. Every exploration asks what a polymer does with what comes in.

**After the last experiment.** We know which numbers of a polymer count, and that loops need exact weights while keepers and turners are exact by definition. We don't know what that exactness is good for.

**Where we want to be.** Networks that predict their world and act on it, and that still do so when their weights are a bit off.

**What this experiment adds.** Every polymer gets a small world to deal with. It reads one number, how far the world is off, and pushes it with another one. That puts it into a loop with something outside of itself.

The [plan](PLAN.md) was written before anything was computed. The [page](page/index.html) shows the results, and lets you try the controllers.

## Settings

| Setting | Value | Why |
|---|---|---|
| Polymers | all 4,442 wirings of up to three monomers that hear A but not B, 672 of them without a switch. For one test, a polymer with four monomers | A is how far the world is off. Signs are free, so wirings that differ only in them count once |
| Weights | free | a controller with 1 and −1 pushes too hard, because every signal is late |
| Keepers and turners | exact inside | |
| Worlds | obeys, adds up, swings, has a mass, runs away | see `worlds.py` |
| Pushes from outside | none, steady, growing, swings of 2, 3, 4 and 6 steps, and steady with a swing of 4 | |
| Can cancel a push | a determinant is 0, whatever the weights are | without a switch, so it's all linear |
| Can hold a world | can cancel the push, and there are weights with which every eigenvalue is below 0.99 | what's left falls to a tenth within 230 steps |
| Search, with switches | the best of 1,500 random draws, improved in 400 rounds. It counts if less than a millionth is left after 3,000 steps, in at least 5 of 10 tries with all weights off by up to 5% | otherwise a tuned wiring that only gets close would count |
| Noise | the reading gets random numbers of size 1. Runs have 1,000 steps | |

## What came out

**1. What has to be inside depends on the push alone.** For wirings without a switch, algebra tells which of them can cancel a push completely:

| Push from outside | Wirings that can cancel it, of 672 | All of them have |
|---|---|---|
| Steady | 112 | a keeper |
| Growing | 17 | two keepers |
| Swing of 4 steps | 157 | a turner |
| Steady, with a swing of 4 steps | 50 | a keeper and a turner |
| Swing of 2, 3 or 6 steps | none | |

It's the same list in all five worlds, and there's no exception. This is the internal model principle of [Francis and Wonham](https://doi.org/10.1016/0005-1098%2876%2990006-6). If the world is still, the polymer hears nothing but zeros, so it has to make the push that's needed all by itself. No monomer swings with 2, 3 or 6 steps, so no wiring cancels such a push for good. With switches, there's no such shortcut, only a search. It turned up 23 for a steady push and 48 for a swing of 4 steps, and all of them have the same copies inside. Where algebra has the answer, the search found 401 of 407. The other six run away too easily when their weights are a bit off.

**2. The world decides whether it can be kept from running away.** This is how many wirings without a switch can hold it:

| World | No push | Steady | Growing | Swing of 4 | Steady and swing |
|---|---|---|---|---|---|
| Obeys | 290 | 75 | 2 | 78 | 26 |
| Adds up | 237 | 29 | none | 67 | 11 |
| Swings | 161 | 45 | 2 | 13 | 6 |
| Has a mass | 65 | 1 | none | 15 | none |
| Runs away | 183 | 14 | none | 42 | 6 |

`keeper(A)` is enough for the world that obeys. `mixer(A, keeper(A))` holds four of the five worlds against any steady push, each with weights of its own. It answers to what's off now and to the sum of all that was off before, and engineers call it a PI controller. The world with a mass takes `mixer(A, mixer(A, keeper(A)))`. What goes through the second mixer arrives a step later, so this one also hears what was off before, and that tells where things are heading. That's a PID controller, and it's the only one of the 672 that holds all five worlds against a steady push. More than 90% of all control loops are of this kind, and most of those are the smaller one ([Åström and Hägglund](https://doi.org/10.1016/S0967-0661%2801%2900062-4)). They can also be read as active inference with a linear model of the world ([Baltieri and Buckley](https://doi.org/10.3390/e21030257)).

**3. Cut off, it goes on.** Once a controller has canceled a push, it's cut off and hears that everything is fine. Of those that do it whatever their weights are, 99% keep pushing as needed, for 400 steps. They have learned the push. Of those that only hold with tuned weights, it's 30%.

**4. Predictive coding is the same circuit.** In the world that obeys, what's left is the push from outside minus what the polymer sets against it. Call the first one the signal and the second one the prediction, and what's left is the prediction error. So whoever predicts by listening to its own errors is a controller that holds the error at 0. `keeper(A)` does it for every weight between 0 and −1. The loop can also close inside: `mixer(A, keeper(↩mixer))` compares by itself, and says only what's new. Without switches, 19 wirings can go silent like this for any steady signal, each with a keeper in the loop, and 19 for any swing of 4 steps, each with a turner in it.

**5. Monomers that share one error take a signal apart.** `mixer(keeper(A), 2nd of turner(A))` predicts a level and a swing that come in as one signal. When nothing is left of the error, the keeper holds exactly the level, and the turner exactly the swing. Nobody assigns the parts. A keeper can't swing, and a turner can't stand still, so there's only one way to leave no error.

**6. Two monomers make a perfect Kalman filter.** Something hidden moves, and A is a noisy reading of it. How large is the squared error of the polymer's guess, compared with the smallest possible one?

| What's hidden | Best with two monomers | Best with three |
|---|---|---|
| Wanders | × 1.00: `mixer(A, mixer(A, ↩1st mixer))` | × 1.00 |
| Drifts: its speed wanders | × 3.30: `mixer(A, keeper(↩mixer))` | × 2.55, and with four × 1.96 |
| Swings, 4 steps | × 1.00: `turner(mixer(A, 1st of ↩turner))` | × 1.00 |
| Swings, 8 steps | × 1.10: `mixer(A, keeper(↩mixer))` | × 1.03 |
| Fades | × 1.00: `mixer(A, mixer(A, ↩1st mixer))` | × 1.00 |

For the wandering value, the filter is a mixer that hears itself. None of our monomers does that, but unfolded into two mixers that hear each other, it's the same filter. `keeper(mixer(A, ↩keeper))` keeps the parts separate: a mixer that compares, and a keeper that holds. That takes a step longer and costs 27%. In return, it's clear what has to be exact. With its dial off by 5%, its error grows by less than 1%. If one side of the comparison counts 5% too much, the guess is 5% too large, and the error grows by 37%, and more the further the hidden value is from 0. For the one that drifts, a comparison like that is useless.

No monomer has a rhythm of 8 steps, and two still get within 10%. To guess through noise, a rough copy is enough. To cancel completely, it isn't.

**7. One sensor sees nearly everything.** For polymers without a switch, in how many can everything inside be moved, or be worked out from the readout alone?

| | With 1 and −1 | With random weights |
|---|---|---|
| A and B move everything | 76% | 83% |
| A alone moves everything | 62% | 69% |
| The readout shows everything | 84% | 87% |

What stays hidden are copies: parts that always say the same, or only show up as a sum. What can't be moved hears only the steady push, or moves like another part. In general, one sensor is enough to tell any number of parts apart, as long as no two of them move in the same way.

## What this means for building networks

- **Three things have to be exact: keepers, turners, and comparisons.** Everything else can be off by a few percent. If a keeper loses 1% per step, 3% of a steady push gets through.
- **Predict with a bank of parts that all hear one error.** Give each part a motion of its own.
- **How much to learn from a surprise is a Kalman gain.** It depends on how fast the world changes and how noisy the readings are.
- **Every monomer in the loop costs a step.** Late corrections have to be smaller.

## Compared with the plan

- **Expectation 1 was half wrong.** With random weights, more can be moved and seen than with 1 and −1. But in 13% to 17% of the polymers, something stays hidden or fixed because of the wiring alone.
- **Expectations 2 and 4 held** without an exception.
- **Expectation 3 held for the swing.** For the wandering value, two mixers in a loop are better than a keeper that hears its own error.
- **Expectation 5 was wrong.** Three monomers hold all five worlds. My first search missed the one that holds a mass, because it needs weights from a small region. Eigenvalues found it, and since then the search starts from what they give.
- **B isn't the goal**, as I had planned. For the polymer, a new goal looks like a kick or a steady push. And comparing a reading with a goal takes one more exact comparison.

## What it can't do

- **One number in, one number out.** With many sensors, there's more to see, and a choice of what to hold.
- **Worlds are linear**, and have at most two numbers inside.
- **With switches, it's only a search.** There may be more wirings that hold a world, and maybe one that does it in another way.
- **The weights are found from outside.** How a polymer could learn them by itself is another question.
- **Swings have whole steps.** Real rhythms don't, and a turner always takes exactly 4.

The papers linked here were read as summaries or abstracts, not in full.

## Questions

1. Should a turner have a dial for its speed? One that turns by any angle, but never grows or shrinks, would cover every rhythm.
2. Who sets the gain when the noise changes? That would take a switch or a graded gate.
3. Does it still work with many sensors and many parts, each correcting only its own error?

## Files

Run everything from the top folder.

- `python -m research.control.check` prints the numbers above (about a minute).
- `write_exact`, `write_hold`, `write_guess` and `write_steer` write the tables, in this order (about 40 minutes together, on two cores), and `build_page` the page.
- `worlds.py` has the worlds and the pushes, and `wirings.py` the polymers. `larger.py` has the one with four monomers.
- `exact.py` tells which pushes can be canceled, and `calm.py` whether the world can be kept from running away.
- `hold.py` searches for weights and tests them (in C, in `fast/`), and `model.py` cuts the controllers off.
- `noise.py` has the hidden things and the Kalman filter, and `comparison.py` finds out what has to be exact.
- `steer.py` counts what can be moved and seen.
- `by_hand.py` runs a polymer and its world in plain Python, to check the fast version.
