# Koopman: does a switch become linear?

**Where we are.** Four of the five monomers are linear. A polymer made of them is one matrix, and its eigenvalues say what it does.

**After the last experiment.** With switches, each set of closed switches has a matrix of its own. Stacked over time, they form a third-order tensor, but something outside of it has to say which matrix comes next.

**Where we want to be.** A linear description that needs nothing from outside, so that everything known about matrices also works for gates.

**What this experiment adds.** Koopman theory: describe the polymer by questions about its future instead of the values of its neurons. How many questions does each polymer need until a fixed matrix answers all of them, and when is there no end?

The [plan](PLAN.md) was written before anything was computed. The [page](page/index.html) shows the results, and [polymers.csv](tables/polymers.csv) lists every polymer with a switch.

## Settings

| Setting | Value | Why |
|---|---|---|
| Polymers | all 15,899 with a switch, up to three monomers | the others are linear already |
| Signals | A and B are on or off at every step | four settings, so four matrices |
| Start | every neuron at 0 | as in the other experiments |
| Switch | on or off: a control above 0 shuts it, and any other does nothing | |
| Number of questions | the rank of a table: a past for each row, a future for each column, and what is said at the end | this is the size of the smallest linear system ([Carlyle and Paz](https://doi.org/10.1016/s0022-0000%2871%2980005-3)) |
| Search | start with short pasts and futures, test on words of 60 and 100 steps, and add the question that was missing | exact, modulo a large prime |
| Doubtful cases | searched again three times with ten times as many words, up to 128 steps | two searches can agree on a wrong size by chance |

## What came out

**1. In most cases, yes.** 3,351 polymers never say anything. Of the other 12,548, 10,538 (84%) have an exact linear version, with one fixed matrix for each setting of A and B. For 2,010, there's no end to the questions.

**2. It takes few numbers.** 4 in the middle case, and at most 10 for 98%. For 85%, looking three steps back and three ahead shows everything that matters.

**3. A gate becomes linear if, and only if, what decides it has a limited memory.** That was tested for each gate on its own, without looking at the polymer's size.

| | Becomes linear | Never does |
|---|---|---|
| All gates have a limited memory | 10,537 | 6 |
| At least one doesn't | 1 | 2,004 |

The other seven were looked at again with ten times as many words. In three, the gates need ever more memory after all. In three others, a gate follows a swing of 4.889 steps per turn. 44 steps are almost nine turns, so its pattern seems to repeat, and it first slips after 788 steps. The last one is too large to tell, with about 65 numbers. So there's no clear exception.

One direction is a theorem: follow the machine that opens the gates together with the neurons, one copy of all values for each of its states, and every step is linear. The other direction could fail for larger polymers, for example if two counting gates cancel each other.

**4. Why counting never ends.** `switch(on, keeper(mixer(A, -B)))` is open as long as A hasn't come more often than B. Each lead of A is a row of its own in the table, so runs of 2n + 2 steps need n + 1 numbers. More numbers only delay the first error.

**5. The third axis is what comes in, not time.** The four matrices are the slices of a third-order tensor, questions × questions × settings, and they never change. That's the answer to whether gating becomes linear if a dimension is unfolded: unfolding time gives matrices that are good for one run. Unfolding the segments gives fixed matrices, but leaves open which one comes next. Unfolding the questions gives fixed matrices and leaves nothing open.

**6. Eigenvalues.** For the 10,075 polymers with up to 8 numbers whose matrices could be written out, they were worked out exactly, for each setting held. 97% have an eigenvalue of 1 (something is held), 96% of 0 (something is forgotten), 19% have ±i (a rhythm of 4 steps), 16% have -1, 5% third roots and 4% sixth roots of 1. Only 1% have any above 1.

## How it was checked

- The matrices of all 10,075 say exactly the same as the polymers for 60 words of a kind that the search never used, with only one, two or three of the four settings in each.
- For small polymers, the search agrees with an exact calculation with fractions.

## What it can't do

- **"No end" isn't proved.** It means that the size kept growing for words of up to 128 steps.
- **Whole numbers only.** With other weights, a loop can fade, and a gate that forgets slowly could be cut off with a small error. That isn't tested here.
- **No noise.**

The papers linked here were read as summaries or abstracts, not in full.

## Questions

1. In a system worth modeling, do any gates depend on a sum that can grow without a limit?
2. Is "it needs few questions" a better measure of how simple a polymer is than its number of monomers?
3. The numbers are answers to "what would you say if". Is that all a prediction is?

## Files

Run everything from the top folder.

- `python -m research.koopman.check` prints the numbers above and puts all matrices to the test (a few minutes).
- `python -m research.koopman.write_table` writes `tables/polymers.csv` (about an hour on two cores), and `build_page` the page.
- `smallest_linear.py` searches for the smallest linear system (in C, in `fast/`), `closing.py` decides if the search ends, and `gates.py` does the same for each gate alone.
- `realize.py` writes the matrices out with fractions, `whole_numbers.py` runs a polymer exactly, and `spectrum.py` finds the eigenvalues.
- `summary.py` counts what's in the table.
