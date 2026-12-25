# Algebraic topology: the plan

Written on 25 December 2026, before anything was computed.

**Question.** What stays the same when a polymer is redrawn, stretched or turned over, and does that say what it can do?

**Setting.** The drawing of a polymer as a space: neurons, signals and the steady push are points, wires are lines between them. All 23,809 wirings of up to three monomers.

**What is measured**

1. *Holes.* How many independent ways there are to walk in a circle, and which of them follow the arrows (loops) or don't (two routes).
2. *What you pick up on the way round.* Every wire takes one step, and some flip the sign. Going round a hole adds up to a delay and a sign. In the language of topology, this is a class in the first cohomology of the drawing, with whole numbers and with signs as coefficients.
3. *Redrawing.* A neuron can be moved in time ([retiming, Leiserson and Saxe](https://doi.org/10.1007/bf01759032)) or turned over (its sign flipped, along with all its wires). Polymers that differ only by that are of one type. Tested: do all polymers of a type have the same readout, up to a delay and a sign?
4. *What can stand still, and what can't be absorbed.* Cohomology of the drawing with the weights as a sheaf ([Hansen and Ghrist](https://doi.org/10.1007/s41468-019-00038-7)).
5. *The surface of resting states* over the plane of all held signals A and B: how many sheets, where it folds, and what its index forbids.
6. *The usual tools for directed networks*, path homology ([Grigor'yan et al.](https://arxiv.org/abs/1207.2834)) and directed cliques ([Reimann et al.](https://doi.org/10.3389/fncom.2017.00048)): do they see anything in graphs this small?

**Left out on purpose.** Families, eigenvalues and information. They come back when the lenses are compared.
