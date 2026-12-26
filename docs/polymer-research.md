# Research on simple polymers

Everything that has been tried out with polymers, in one place. A polymer is a network built from the five monomers: relay, mixer, switch, keeper and turner. Most of this is about all 23,809 of them that have up to three monomers.

These are explorations, so some of it will turn out wrong. What's settled goes into [the book](../book/README.md). To learn all of this step by step, follow [the learning path](learning.md).

## The explorations

| | Question | What came out | Read | Look | State |
|---|---|---|---|---|---|
| 1 | What does every simple polymer do? | Twelve families. Lines pass on, two routes compare, loops create | [write-up](../research/simple_polymers/README.md) | [atlas](https://claude.ai/artifact/VxEbzZca5QvoZyokTQ6EE7) | done |
| 2 | Can that be read from the matrix? | Yes, from eigenvectors, if there's no switch | [write-up](../research/eigenvectors/README.md) | [eigenvectors](https://claude.ai/artifact/VEDhjVWRdcy5zo2NnbZMAt) | done |
| 3 | What stays when a polymer is bent and shortened? | Its holes. Each has just a delay and a sign | [write-up](https://github.com/NGL321/ggnns/blob/topology/research/topology/README.md) | [holes](https://claude.ai/artifact/KS24cmGR76p2Ss6wJtyEzY) | branch `topology` |
| 4 | What does a polymer know, and how much does it keep? | Five kinds of memory. Only a switch forgets bit by bit | [write-up](https://github.com/NGL321/ggnns/blob/information/research/information/README.md) | [knowing](https://claude.ai/artifact/U4SjvHyF6KANkcfytTi5CR) | branch `information` |
| 5 | What do eigenvalues say if a switch is a change of matrix? | Multiply the matrices of one round. What's hard is when a switch closes | [write-up](https://github.com/NGL321/ggnns/blob/switching/research/switching/README.md) | [film](https://claude.ai/artifact/BFYgDSKmK46Mugbc8zdrYa) | branch `switching` |
| 6 | Does a switch become linear if time or another dimension is unfolded? | Yes for 84% of the polymers with a switch that ever say something: one fixed matrix for each setting of A and B. Never if a gate depends on a count | [write-up](https://github.com/NGL321/ggnns/blob/koopman/research/koopman/README.md) | [Koopman](https://claude.ai/artifact/CsAKonk6cw2wY9qQkZoN7q) | branch `koopman` |
| 7 | Are large networks built from the eigenvectors of small ones, like a signal from wavelets? | As a way to design them, yes: boxes inside boxes. Trained weights hardly look like it. The spectrum says what a network can predict, once it listens to itself | [write-up](https://github.com/NGL321/ggnns/blob/wavelets/research/wavelets/README.md) | [wavelets](https://claude.ai/artifact/RtCnugnmMj8qHKe2P1Mwhd) | branch `wavelets` |
| 8 | What kind of machine is each polymer, and what are its prime parts? | 14,201 are finite, but only 2,728 differ. The monomers aren't the primes: flip-flops and circles only come from loops, and twelve small polymers have a part that can't be split into circles | [write-up](https://github.com/NGL321/ggnns/blob/automata/research/automata/README.md) | [machines](https://claude.ai/artifact/V4gKKhKjhXT7P7TrtaPBxL) | branch `automata` |
| 9 | When do two polymers mean the same, and what survives when parts are joined? | 13,088 meanings for 23,809 polymers. Twelve rules explain 99% of the repeats. Feeding and adding keep all eight properties that were tested. A loop can lose three: forgetting, settling and bounds | [write-up](https://github.com/NGL321/ggnns/blob/categories/research/categories/README.md) | [meanings](https://claude.ai/artifact/UbaRv1WtEckzUoPtpJSw2U) | branch `categories` |
| 10 | What can be steered, seen, predicted and held? | To cancel a push completely, a polymer needs a copy of it inside: a keeper for a steady one, a turner for a swing of 4 steps. Predictive coding is the same circuit. One wiring of three monomers holds all five test worlds, and two mixers in a loop are a Kalman filter | [write-up](https://github.com/NGL321/ggnns/blob/control/research/control/README.md) | [a model inside](https://claude.ai/artifact/EpB1HmUDkEst6UDGTausNu) | branch `control` |

Each exploration from 3 on has a branch of its own and doesn't use the others, so that no view colors the next one. They're merged after they've been looked through and discussed.

## Weights: from ±1 to any number

A stream of its own, because everything above looks at the graph with weights of 1 and −1. Which findings are about the graph, and which only hold at ±1? That has to be clear before any weights are learned.

| | Question | What came out | Read | Look | State |
|---|---|---|---|---|---|
| W1 | What does each polymer do if its weights are any numbers? | Mostly the same: with 5% off, 88% stay in their family. Each monomer brings at most one number that counts. Amounts held in loops are lost at 1%, choices aren't. ±1 sits on borders between behaviors, and beyond them there's chaos | [write-up](https://github.com/NGL321/ggnns/blob/weights/research/weights/README.md) | [weights](https://claude.ai/artifact/ANUL8kivsmaNKVDnXqa8sA) | branch `weights` |

## Taking networks apart

The second stream. Everything above asks what small parts can do. This one looks for such parts in large networks. The aim is parts with a name, and the proof is a smaller network that does the same.

| | Question | What came out | Read | Look | State |
|---|---|---|---|---|---|
| T1 | Known parts are hidden in large networks. When can they still be found? | Clutter breaks a network before it hides a part. Copies help, from about 8 on. Turned coordinates hide the wires, but not what they do. Shared neurons can hide a part in a network that still works: the search misses 44% of them if 300 neurons play in 4 teams each, and 6% if 3,000 play in 8 | [write-up](https://github.com/NGL321/ggnns/blob/hiding/research/hiding/README.md) | [hide and seek](https://claude.ai/artifact/QJoWJT7rmp72nq5vVzHVN8) | branch `hiding` |

## The summary

What explorations 1 and 2 add up to is in [Polymers: what we know so far](../research/README.md), also as [a document](https://claude.ai/artifact/DvjvAxTiHvJF1vcFov6xVJ). The others join it once they've been discussed.

## Opening the pages

The claude.ai links only open for their owner until they're shared. Every page is also in the repository, in the folder `page` or `atlas` next to its write-up. GitHub shows such a file as code, so download the folder and open `index.html`.

## Corrections

- **25 December 2026, explorations 1 and 2.** A control was a wire with a weight of −20. If the control goes below zero, that pushes its switch further open. But a switch is meant to be on or off. With strict switches, 3,031 of the 15,899 polymers with a switch land in another family, and "Run away" shrinks from 1,792 of them to 311. Polymers without a switch are not affected. Explorations 4 to 10 use strict switches. The atlas hasn't been redone yet.

## Adding one

1. Make a branch, and a folder in `research` with a `PLAN.md`: the question, what is measured, and what would prove the idea wrong. Commit it before computing anything.
2. Start from [`research/given.py`](../research/given.py), which lists the polymers, and [`research/look`](../research/look/README.md), which has the look of the pages.
3. Write a `README.md` with the settings, the results and what it can't do, and tests that compare the text with the results.
4. Add a line to the table above.
