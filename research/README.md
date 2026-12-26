# Polymers: what we know so far

The current picture across all experiments, updated after each one. Last change: 25 December 2026. All explorations, also those that aren't part of this summary yet, are listed in [Research on simple polymers](../docs/polymer-research.md).

## In short

A loop decides what a polymer can keep, repeat or choose, and the routes around it decide what can be seen of that from outside. For polymers without a switch, that can now be read from the matrix, without running anything. For polymers with a switch, it can't yet.

## What works

1. **Sorting polymers by what they do**, with their build as the second level. Parts and wiring alone don't line up with behavior. (Experiment 1)
2. **Reading the family from eigenvectors.** Without a switch, this gives the same family as running the polymer in 7,909 of 7,910 cases. (2)
3. **Explaining the three shapes.** Experiment 1 found that lines pass on, two routes compare and loops create. Experiment 2 shows why: only loops make eigenvalues, and routes only change eigenvectors.
4. **Starting with weights of 1 and −1.** With at most one independent loop, the signs settle whether each eigenvalue is zero, positive, negative or complex. (2)
5. **Two simple requirements.** What holds or chooses has a loop that pushes on. What swings has a negative or complex eigenvalue, without exception if there's no switch. (2)

## What doesn't

1. **One matrix for a polymer with switches.** Its eigenvalues guess the family about half the time. (2)
2. **In-degree and out-degree as the main Laplacian.** In-degree can't tell a keeper from a relay. (2)
3. **The families as they stand.** 14 polymers of two monomers go back and forth only while a signal is held, and no family covers that. (2)
4. **Weights of ±1 for everything.** Nothing can fade slowly with them, so all leaky memories are missing. (2)
5. **Memories that need exact weights.** With weights up to 5% off, two switches that close each other always kept their memory. Most others drifted. (1)
6. **A control with a weight of −20.** Below zero it pushes its switch further open, which a switch shouldn't do. With strict switches, 3,031 of 15,899 polymers with a switch change their family, and most of "Run away" is gone. (1, 2)

## Methods compared

How often the family of a three-monomer polymer is guessed right from the others:

| Known about the polymer | Without a switch | With a switch |
|---|---|---|
| Eigenvalues, degree 1 for every neuron | 94% | 54% |
| Eigenvalues, in-degree | 84% | 52% |
| Monomers and shape | 70% | 45% |
| Eigenvalues, magnetic Laplacian | 68% | 49% |
| Eigenvalues, out-degree | 66% | 45% |
| Nothing: always the largest family | 43% | 23% |

Reading eigenvectors isn't a guess and needs no other polymers. It only works without a switch.

## Open

1. How does a polymer with switches move between its matrices? The chooser and the clock are worked out, the rest isn't.
2. What appears in the row of the table that ±1 leaves empty?
3. What replaces eigenvectors for networks without loops, such as an MLP? Singular vectors are the first candidate.
4. Does a polymer keep its behavior inside a bigger one? Its eigenvalues stay as long as no new loop runs through it. Whether they can still be seen is open.

## Experiments

1. [Simple polymers](simple_polymers/README.md): every polymer of up to three monomers, built, run and sorted
2. [Eigenvectors](eigenvectors/README.md): three Laplacians for each of them, and what their eigenvectors say
