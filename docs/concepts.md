# Concepts

## One rule

Everything here is one rule, applied by every neuron:

$$
x_v \;=\; \varphi_v\Big(\underbrace{\sum_{u \to v} A_{vu}\, x_u}_{\text{what it hears}} \;+\; b_v\Big)
$$

- $x_v$ is the value that neuron $v$ sends
- $A_{vu}$ is the weight on the wire from neuron $u$ to neuron $v$
- $b_v$ is the neuron's constant input, called its *push*
- $\varphi_v$ is its *response*: `straight`, `relu`, `square` or `tanh`

In the matrix $A$, **rows listen and columns send**. Values stand in a column on the right, so $A x$ is what every neuron hears.

A wire acts either *now*, within the same step, or *next*, carrying the previous step's value. Feedforward networks have only the first kind. Anything that loops needs the second: memories, rings, and areas that talk both ways.

## Two forms of one network

| | Flat graph | Shape |
|---|---|---|
| Made of | neurons and wires | vertices and cables |
| Neurons | one by one | rows that share a response, along one or more axes |
| Connections | one by one | cables that follow a rule along each axis |
| Nesting | none | a vertex can be another shape, as deep as you like |
| Size | grows with the network | grows with the *idea* |

Think of a knitting pattern and a sweater. The pattern says "repeat 40 times", and the sweater has every stitch. `unroll` knits, and `parse` works out a pattern from the stitches.

Many shapes can unroll to the same flat graph, just as one sweater can be written down in several ways. They count as the same network, grouped differently.

## Wiring and weights are separate

A wire doesn't hold its weight. It holds a *weight ID*, and wires that share an ID share a weight. That is what makes a convolution a convolution: each window has wires of its own, but they all use the same few IDs.

So the wiring says how neurons can be grouped, and the weights say what each neuron does.

## Five monomers

The smallest useful things a neuron can do with what it hears:

| Monomer | What it does | What it takes |
|---|---|---|
| relay | passes on one sender | one wire |
| mixer | adds several senders | two or more wires |
| switch | passes a signal only if another sender allows it | a ReLU, and a sender strong enough to silence it |
| keeper | holds its own value | a wire to itself |
| turner | goes around in a circle | two neurons that push each other with opposite signs |

`monomers(flat)` names them, neuron by neuron. A neuron can be more than one at once: a memory cell is usually a keeper and a mixer.
