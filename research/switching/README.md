# Switches as a film of matrices

**Where we are.** Without a switch, a polymer is one matrix, and its eigenvectors tell what it does. That's experiment 2.

**After the last experiment.** With a switch, one matrix gives the right family only about half the time, because each set of closed switches has a matrix of its own.

**Where we want to be.** A spectral theory that also works with switches, so that larger networks can be read from their wiring.

**What this experiment adds.** One matrix per step, stacked: a third-order tensor with time as its third axis. What do its eigenvalues say, frame by frame and together?

The [plan](PLAN.md) was written before anything was computed. The [page](page/index.html) shows the results, and [films.csv](tables/films.csv) lists every film that keeps switching.

## Settings

| Setting | Value | Why |
|---|---|---|
| Runs | all 15,899 polymers with a switch, with nothing, A, B or both held | 63,596 runs |
| Start | every neuron at 0, 400 steps | as in the other experiments |
| Switch | on or off: a control above 0 shuts it, and any other does nothing | see result 5 |
| Shut | held shut by its control, or by hearing something below 0 | a switch that hears exactly 0 is open, and nothing comes |
| Frame | the wiring between neurons, with the rows of shut switches empty | the control isn't in the matrix. It picks the frame |
| Repeats | the last half of a run shows the same pattern of shut switches at least three times | patterns of up to 60 steps |
| Erases, keeps, grows | largest eigenvalue 0, 1, or above 1 | whole-number matrices have nothing in between |

## What came out

**1. Most films stop.** 55,599 runs (87%) end on one frame, so one matrix is enough. 7,356 keep switching in a pattern, and 641 have none that repeats within 60 steps.

**2. For the others, frames multiply.** What counts is the product of all frames of one round. Laid out flat, with one copy of every neuron per step, the film is an ordinary matrix whose eigenvalues are the K-th roots of those of the product.

| Best single frame → whole film | Runs |
|---|---|
| Right: erases, keeps, grows | 2,854, 3,571 and 493 |
| Promises to keep, erases | 345 |
| Promises to grow, keeps | 84 |
| Promises to grow, erases | 9 |

A film that erases does so within 10 steps, with nine exceptions that take 27.

**3. A film never does more than its best frame.** That holds for all 7,356, and for every other order of frames, too: 14,388 polymers have no frame that grows, and no order of their frames does. For 14,143 of them that's certain, because they have finitely many products. For 245 it was checked for the first 20,000.

**4. With four monomers, that breaks.** Two mixers that hear themselves and feed each other through a switch: every frame has a largest eigenvalue of 1, but shutting the two switches in turns makes it grow by 1.325 per step. Among random polymers with only calm frames it's rare: none of 20,659 with three monomers, 2 of 45,489 with four, 1 of 23,654 with five and 3 of 8,057 with six.

**5. A control isn't a weight.** With a control of -20 inside the matrix, the best frame is right for only 61% of the films. Left out, so that it only picks the frame, it's 94%.

**6. All that's hard is in the record.** A film never needs more than one slice for the wiring and one for each switch: W(t) = W - sum of c(k, t) S(k), where S(k) is the row of switch k and c(k, t) is 1 while it's shut. The tensor over time is a small fixed tensor times a record.

**7. Films tell the family better, but not well.** With strict switches, one matrix guesses 43% of the families of three-monomer polymers, and a film 56%. Always guessing the largest family gives 23%. In 581 polymers, the film itself depends on which signal came first.

**8. A third axis can mean four things**, and each has its own theory.

| Third axis | How the slices act | What fits |
|---|---|---|
| time | one after the other | eigenvalues of the product ([periodic systems](https://doi.org/10.1007/978-1-84800-911-0)) |
| delay | all at once, each on an older value | powers of λ, and a Fourier transform along the axis ([T-product](https://doi.org/10.1016/j.laa.2010.09.020)) |
| who controls | neurons multiply neurons | tensor eigenvalues of [Lim](https://arxiv.org/abs/math/0607648) and [Qi](https://doi.org/10.1016/j.jsc.2005.05.007) |
| which case | any order, or picked by the signals | the most any order can do ([joint spectral radius](https://doi.org/10.1007/978-3-540-95980-9)), and Koopman |

These papers and books were read as summaries or abstracts, not in full.

## What it can't do

- **Say when a switch closes.** The record is an input here. What writes it is the question of the Koopman and automata explorations.
- **Films without a pattern.** Where a gate listens to something that never repeats, there's no round to multiply.
- **Changing signals.** All signals are held.

## Questions

1. Should a polymer be described by two things from now on: a linear wiring, and a small machine that writes the record?
2. Nothing grows by switching alone up to three monomers. Is that a safety rule for building larger ones?
3. The pump needs a rhythm from outside. Could a polymer drive itself like that?

## Files

Run everything from the top folder.

- `python -m research.switching.check` checks the statements above (under a minute), `guess_family` those on families, and `larger` those on more than three monomers (a few minutes).
- `python -m research.switching.write_table` writes `tables/films.csv`, and `build_page` the page.
- `film.py` finds the pattern of shut switches (in C, in `fast/film.c`) and makes the frames. `growth.py` multiplies them, `statistics.py` compares frames with films, and `orders.py` tries all orders.
