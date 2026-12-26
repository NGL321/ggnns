# Eigenvectors as wavelets

**Where we are.** Every network without switches is a matrix, and its eigenvectors say what it does. Large networks are too large to look at that way.

**After the last experiment.** The eigenvectors of all simple polymers are known (experiment 2). An idea came up while looking at them: they could be wavelets, and a large network their composition, like an inverse wavelet transform. Its spectrum might then explain what a network can rebuild and predict.

**Where we want to be.** A way to build large networks from small ones on purpose, and to know what the spectrum explains and what it doesn't.

**What this experiment adds.** The idea is split into claims, and each gets a test that it can fail.

The [plan](PLAN.md) was written before anything was computed. The [page](page/index.html) shows the results.

## What holds and what breaks

| Claim | Verdict |
|---|---|
| There's a wavelet among the simple polymers | Yes |
| Choose a spectrum, and you get a network | Yes |
| Every network without switches is made of small loops | Yes, exactly |
| Eigenvectors are wavelets | Only in nested networks |
| Trained weights are made that way | Hardly |
| The spectrum says what a network can predict | Yes, once it listens to itself |
| It explains all that a network does | No, switches do the rest |

## Settings

| Setting | Value | Why |
|---|---|---|
| Polymers | all 7,910 without a switch, up to three monomers | a switch has no spectrum of its own |
| Signals | 200 each of 256 steps: six jumps, three swings, lines of two photos, noise | local, periodic, natural, and neither |
| Enough pieces | 95% of a signal's energy, average taken out | |
| Trained weights | 14 matrices: 9 of a speech detector (Silero VAD 6.3), 3 of a network for file types (Magika 1.0.3), 2 trained here on digits | two networks in real use, and one to compare |
| Numbers kept | a tenth of the matrix. Each step of a tree costs one of them, with an angle of its own two | |
| Networks that predict | 16 neurons, 6,000 rounds of Adam, noise of 0.05 | small enough to see every eigenvalue |

## What came out

**1. The first wavelet is a polymer.** `mixer(A, relay(A))` and `mixer(A, -relay(A))` are the two halves of Haar's transform. Built from relays and mixers and run step by step, it rebuilds a random signal exactly, two steps later per level. Simple polymers make 18 different filters. Seven pairs of them keep the energy of every signal, and 145 of all 153 pairs can be undone.

**2. A spectrum fixes a network.** With Haar's wavelets as eigenvectors and one eigenvalue per scale, the weights form boxes inside boxes: modules of modules, with a chosen memory for each scale.

**3. Every network without switches is a row of small loops.** One leaky keeper for each real eigenvalue, one damped turner for each complex pair, and relays for zeros, between two layers of mixers. All 7,910 polymers say the same after being taken apart and put together again (largest error 2e-11), and none needs more than six loops.

**4. Eigenvectors are waves more often than wavelets.** Those of a ring spread evenly over all its neurons. Those of the speech detector's recurrent weights spread over 55 to 60 of 128 neurons, against 63 to 64 for the same weights shuffled.

**5. Rebuilding proves nothing, but few pieces do.**

| Pieces for 95% | Wavelets | Waves | Random |
|---|---|---|---|
| Jumps | 8 | 16 | 142 |
| Lines of photos | 12 | 26 | 143 |
| Three swings | 137 | 14 | 142 |
| Noise | 141 | 142 | 141 |

**6. Trained weights are hardly made of wavelets.** In a wavelet tree, the two most similar neurons become their sum and difference, then the next two. That helps in all 14 matrices, and never by more than 0.8 points if the weights are shuffled. But the gain is 0 to 9 points in the networks that are in use (1.4 in the middle case) and 10 in the one for digits. Three quarters of it come from single pairs, without any tree. A free choice of angles adds little.

**7. The spectrum says what a network can predict, once it listens to itself.** A network without switches learned to predict three swings. The eigenvalues of its wires alone stay 0.24 away from the rhythms of the signal. With its own prediction fed back in, they match to 0.0003. When the signal changes, they move to the new rhythms (0.0004). After 40 steps of listening it carries the signal on by itself for 60 more. This is the [internal model principle](https://doi.org/10.1016/0005-1098%2876%2990006-6).

**8. The spectrum isn't enough.** With other wires that have exactly the same eigenvalues, the error goes from 0.4% to 93%.

**9. Switches choose a spectrum.** If the rhythm depends on a cue, a network without switches misses 12.7%, and one with switches 0.6% (0.5% is noise). With the cue off and on, it has the right rhythm each time (0.00005 and 0.0009 away).

## What it can't do

- **Networks without loops.** All their eigenvalues are 0. The transform of Haar is an example: it's made of wavelets, but its own spectrum is empty.
- **Weights in both directions.** Haar's networks are symmetric. Composing directed ones needs different patterns for hearing and saying.
- **Large trained networks.** 14 matrices of three networks are few. Language models could be different.

## Known before

[Multiresolution matrix factorization](https://proceedings.mlr.press/v32/kondor14.pdf) takes symmetric matrices apart into small rotations, [spectral graph wavelets](https://doi.org/10.1016/j.acha.2010.04.005) come from a Laplacian, and [WaLRUS](https://arxiv.org/abs/2505.12161) is a recurrent network whose state holds wavelet coefficients. The [Linear Recurrent Unit](https://arxiv.org/abs/2303.06349) is a row of damped turners between mixers. [Boyd and Chua](https://doi.org/10.1109/tcs.1985.1085649) showed that a linear memory with a nonlinear readout can do everything that slowly forgets. Read as abstracts or summaries, not in full.

## Questions

1. Should the first superstructures be boxes inside boxes, with a chosen memory for each scale?
2. Should each setting of the switches get a spectrum of its own, one per task?
3. Trained weights gain so little from scales. Is that the networks, or the way they are trained?

## Files

Run everything from the top folder.

- `python -m research.wavelets.check` checks the statements about polymers and signals (under a minute).
- `python -m research.wavelets.write_tables` measures signals and trained weights (a few minutes; `trained.py` says where the weights come from), and `python -m research.wavelets.predict` trains the networks (3 minutes, needs JAX).
- `python -m research.wavelets.build_page` writes the page from those tables.
- `filters.py` and `haar.py` have the wavelets, `nested.py` builds a network from a spectrum, `modes.py` takes polymers apart, `pieces.py` counts pieces, and `tree.py` and `compress.py` do the same for weights.
