# Koopman: the plan

Written on 25 December 2026, before anything was computed for all polymers. Five polymers had been tried by hand.

**Question.** A switch is the only monomer that isn't linear. Does it become linear if the polymer is unfolded, into time or into one more dimension?

**Setting.** Every neuron starts at 0. A and B are on or off at every step. All 23,809 wirings of up to three monomers, with all that have a switch as the main interest.

**What is measured**

1. *The smallest linear version.* Every past is a row, every future a column, and the entry is the readout at the end. The rank of this table (a Hankel matrix) is the size of the smallest linear system with the same readout, with one matrix for each setting of A and B ([Carlyle and Paz 1971](https://doi.org/10.1016/s0022-0000%2871%2980005-3); as stated by [Li, Precup and Rabusseau](https://arxiv.org/abs/2010.10029)). If the rank stops growing, gating has become linear.
2. *The guess to be tested.* It stops growing if, and only if, everything that decides a gate has a limited memory.
3. *How far to unfold.* The number of steps of past and future after which the rank no longer grows.
4. *Eigenvalues* of those matrices while a signal is held.
5. *What's lost otherwise.* For polymers without a finite linear version: how close does one of limited size come?

**What would prove the guess wrong.** A polymer with a gate that counts and still a finite rank, or one with a limited memory and a rank that keeps growing.
