# Switches as a matrix that changes over time: the plan

Written on 25 December 2026, before anything was computed for this experiment.

**Question.** A switch swaps the matrix. So take one matrix per step and stack them: a third-order tensor, with time as its third axis. What do its eigenvalues and eigenvectors say?

**Setting.** All polymers of up to three monomers with a switch, started at 0, with nothing, A, B or both held.

**What is measured**

1. *The tensor.* How the frames of one polymer differ, and how many independent ones there are.
2. *Frame by frame.* The eigenvalues of each frame, and how often they give the wrong idea of what happens over time.
3. *All frames together.* The eigenvalues of the product over one period, and of the unfolded matrix that has all frames in it.
4. *Eigenvectors that move.* One pattern per frame, each turning into the next.
5. *Existing eigenvalues for tensors.* Those of [Lim](https://arxiv.org/abs/math/0607648) and [Qi](https://doi.org/10.1016/j.jsc.2005.05.007), and those of the T-product ([Kilmer and Martin](https://doi.org/10.1016/j.laa.2010.09.020)): do they fit a third axis that is time?
6. *From the wiring alone.* What the switches could do at most, in any order ([joint spectral radius](https://doi.org/10.1007/978-3-540-95980-9)).
7. *Does it tell the family?* With one matrix, experiment 2 guessed right 54% of the time.

This one builds on experiment 2, so it does use its families. Koopman has a branch of its own.
