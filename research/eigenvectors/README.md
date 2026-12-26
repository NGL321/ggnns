# Eigenvectors of simple polymers

**Where we are.** Every polymer is a weighted matrix. The [first experiment](../simple_polymers/README.md) built all 23,809 polymers of up to three monomers, ran them, and sorted them into families by what they do.

**After the last experiment.** The families were found by testing. Nobody could say why a polymer belongs to one, or which ones the tests had missed. Parts and shape together guessed the family about half the time.

**Where we want to be.** Able to read what a polymer does from its matrix, without running it. That is what designing larger ones needs.

**What this experiment adds.** The eigenvectors of every polymer, for three ways to build a Laplacian. Without a switch, they are enough to tell the family. With a switch, they aren't yet.

> **Correction, 25 December 2026.** A control has a weight of −20 here, so one below zero pushes its switch further open. A switch is meant to be on or off. The families that this experiment guesses come from the first one, which has that flaw, and so do the two worked examples of a chooser and a clock. The matrices count a control as −1. Nothing changes without a switch.

## Settings

| Setting | Value | Why |
|---|---|---|
| Matrix | rows hear, columns send, signals included as neurons that are held | as in the rest of the project |
| Weights | 1 and −1, also for the control of a switch | signs first; `turn_dials.py` tries other sizes |
| Laplacian | L = D − W | |
| Degree, "once" | 1 for every neuron, 0 for a signal | one step of the polymer is then exactly x ← x − Lx |
| Degree, "in" | the row, added up without signs | what a neuron hears |
| Degree, "out" | the column, added up without signs | what a neuron sends |
| Eigenvalues | exact characteristic polynomial, repeated roots split off exactly | rounding pulls repeated ones apart |
| Missing eigenvectors | filled with vectors that turn into the one before them | so that every polymer has a full basis |
| Guessing a family | majority among the other polymers with the same eigenvalues; ties count in part | a polymer never helps to guess itself |
| Other sizes | 60 draws per polymer, each weight between 1/3 and 3, seed 1 | every polymer has draws of its own, so that no result can change which weights the next one gets |

Adding up without signs is the "opposing rule" of [Shi, Altafini and Baras](https://arxiv.org/abs/1706.03362). With signs, a mixer that subtracts would get a degree of 0.

## What came out

**1. Loops make the eigenvalues, and routes only show in the eigenvectors.** With degrees counted once, cutting all wires that lie on no loop changes no eigenvalue, in any of the 23,809 polymers. So a polymer keeps its eigenvalues inside a bigger one, as long as no new loop runs through it. `mixer(A, relay(A))` and `mixer(A, relay(-A))` have the same eigenvalues, but the readout settles at 2 in the first and at 0 in the second. That makes one a combiner and the other a change detector.

**2. Two numbers sort the families.** One step multiplies a pattern by λ = 1 − μ. Its angle says how far the pattern turns, and its size how long it lasts.

| | Keeps its direction | Turns |
|---|---|---|
| Gone in a few steps | Combiners; change detectors if the readout settles at 0 | |
| Fades slowly | *leaky holders, not possible with ±1* | *damped ringers, not possible with ±1* |
| Lasts | Holders (echoes are in both columns) | Ringers; clocks if a steady push wakes it up |
| Lasts, an eigenvector is missing | Growers | Growers that swing |
| Grows | Run away | Run away, swinging |
| Grows until a switch closes | Choosers | Clocks |

**3. Without a switch, eigenvectors tell the family.** `read_family.py` runs nothing and agrees with the tests for 7,909 of 7,910 polymers. The exception is three keepers in a row, which grow like t² and which the tests call "Run away". Eigenvalues alone agree for 6,073: they don't say whether a signal reaches a pattern, or whether the readout takes part in it.

**4. A degree of 1 works best.** Share of families guessed right from the eigenvalues, for the distinct polymers of three monomers:

| | Without a switch (752) | With a switch (5,331) |
|---|---|---|
| Degree 1 | **93.6%** | **54.1%** |
| In-degree | 84.4% | 51.7% |
| Out-degree | 66.2% | 45.1% |
| Real by force: every wire both ways | 67.9% | 48.6% |
| Real by force: magnetic Laplacian | 67.7% | 48.6% |
| For comparison: monomers and shape | 69.7% | 45.3% |
| Always the largest family | 42.7% | 22.6% |

In-degree can't see a keeper: its wire to itself adds 1 to the degree and takes 1 away again, so the Laplacian is the one of a relay. This holds for all 2,994 polymers with a keeper. In- and out-degree also depend on how many wires come from outside, so the same loop gets other eigenvalues in other places. In-degree is right where neurons average, as in softmax attention, whose rows add up to 1. Out-degree is the in-degree of the reversed graph, which is the one that backpropagation runs on.

**5. Signs settle the kind of eigenvalue if there is at most one independent loop.** Zero, positive, negative or complex stayed the same for all sizes that were tried in 15,197 of 15,197 polymers with up to one loop, 4,822 of 6,864 with two, and 737 of 1,748 with three. Only products around loops matter ([Engel and Schneider 1973](https://people.math.wisc.edu/hans/paper_archive/other_papers/hs042.pdf)). With in-degree, even whether they are real or complex is settled for only 9,656 of all 23,809.

**6. With ±1, nothing fades slowly.** Each pattern is gone after a few steps, lasts forever, or comes with another that grows. This is a theorem of Kronecker ([as stated here](https://arxiv.org/abs/2101.06710)), and it holds for all 23,809. So the empty row of the table comes from the choice of weights. The [Linear Recurrent Unit](https://arxiv.org/abs/2303.06349) learns eigenvalues in exactly that row.

**7. What swings has a negative or complex eigenvalue.** All 4,798 without a switch, and 6,378 of 6,536 with one. In the others, a control's real weight of −20 or a change of matrix makes the difference.

**8. The atlas misses a behavior.** 14 distinct polymers of two monomers go back and forth only while a signal is held. The atlas has them under Combiners (6), Gates (6) and Ringers (2). They look like clocks that take a signal as their steady push.

**9. What holds, and what chooses, has a loop that pushes on** (963 of 963, and 46 of 46). For systems in continuous time, this is [Thomas's rule](https://arxiv.org/abs/q-bio/0403033).

## What it can't do

- **Switches.** Each combination of open and closed switches has a matrix of its own. One set of eigenvalues guesses the family about half the time.
- **Networks without loops**, such as an MLP. All neurons have the same eigenvalue, and everything is in the vectors that fill the gaps. Singular vectors are the usual tool there. [Goldman 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2674525/) shows how much such a network can still do.
- **Repeated eigenvalues** leave a choice of eigenvectors. Here each held signal gets its own, and the rest are as simple as possible.

## Files

- `python check_rules.py` checks the rules above on every polymer (under a minute).
- `python compare_degrees.py` compares the Laplacians.
- `python turn_dials.py` tries other sizes of weights (about a minute).
- `python write_tables.py` writes `tables/eigenvectors.csv` (every eigenvector of the 156 distinct polymers of one and two monomers) and `tables/eigenvalues.csv` (all 6,239 distinct ones). `python write_tables.py 3` writes the eigenvectors for three monomers as well.
- `python build_page.py` writes `page/index.html`, where each eigenvector is drawn on its polymer.
- `find_eigenvectors.py` does the main work, and `answers.py` finds out which patterns a signal wakes up.

In the tables, `0` is the monomer that is read out, `1y` is the second neuron of a turner, and complex numbers are written as Python writes them. For polymers with a switch, the eigenvectors belong to the wiring alone, as if the switch never closed.
