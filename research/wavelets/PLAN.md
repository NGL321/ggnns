# Wavelets: the plan

Written on 25 December 2026, before anything was computed.

**The idea to test.** The eigenvectors of simple polymers might serve as wavelets. A large polymer would then be composed of them, like a signal in an inverse wavelet transform. And since the Laplacian says how signals change over time, its spectrum might explain what a network can rebuild and predict.

That's several claims in one. Each gets a test that it can fail.

1. *There's a wavelet among the simple polymers.* Two of them split a signal into sums and differences, and mixers rebuild it. With wires of 1, 2, 4, ... steps this is the transform of Haar. **Fails if** the rebuilt signal differs from the original in any step.
2. *Eigenvectors are wavelets.* Wavelets are local and come in scales. Which eigenvectors of polymers are, and which are waves that spread over everything?
3. *A network without switches is a composition of simple polymers.* One small loop for each eigenvalue, between two layers of mixers. **Fails if** the composition says something else than the original, for any of the polymers without a switch.
4. *Choosing a spectrum gives a network.* What do networks look like whose eigenvectors are wavelets?
5. *Few pieces are enough.* Any full set of vectors can rebuild any signal, so rebuilding alone proves nothing. How many pieces does it take for signals with jumps, with rhythms, from photos, and for noise? Compared with random pieces.
6. *Trained weights are such compositions.* In weight matrices of real trained networks, combine the two most similar neurons into their sum and their difference, then go on with the sums: a wavelet tree. How much of the matrix is in its largest 10% of numbers then? Compared with the same weights in random order, with trees of random pairs, and with singular vectors that use as many numbers. **Fails if** it's no better for trained weights than for shuffled ones.
7. *The spectrum is what predicts.* Train small networks to predict sums of swings. Do the eigenvalues of the swings turn up in the network? If the signal changes, do they follow? What is missed without switches if the next value depends on a cue? **Fails if** predictions are good and the eigenvalues are elsewhere.

**Known before.** [Multiresolution matrix factorization](https://proceedings.mlr.press/v32/kondor14.pdf) builds symmetric matrices from small rotations, [spectral graph wavelets](https://doi.org/10.1016/j.acha.2010.04.005) take wavelets from a Laplacian, and [WaLRUS](https://arxiv.org/abs/2505.12161) builds recurrent networks whose state holds the wavelet coefficients of the past. Read as abstracts or summaries, not in full.
