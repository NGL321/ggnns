# A learning path

Six stops, in the order that taking existing networks apart needs them. At each stop, read first. Then answer the questions before opening them, and work the example on paper. Move on once you're rarely wrong. The reading takes about an hour in all, so most of the time goes into the questions.

The claude.ai links only open for their owner. Every page is also in this repository, next to its write-up: see [Research on simple polymers](polymer-research.md).

## 1. What the object is

**Read:** chapters 1 and 2 of [the book](https://claude.ai/artifact/PzLfpwDh8r4TRuXqsp6mbb), about 20 minutes.

**You're through when** you can look at a matrix and say who hears whom, and what gets from one neuron to another in two steps.

<details><summary>Three neurons in a ring pass on what they hear: 1 → 2 → 3 → 1. You tap neuron 1 once. When does neuron 3 say something?</summary>

After 2 steps, then after 5, 8, 11 and so on. Each wire takes one step, and the tap never finds a way out. That makes a loop a memory. In chapter 1 this ring has a response that bends, so there the tap gets quieter each time.

</details>

<details><summary>Now unroll the ring, so that every step gets its own copy of the three neurons. What are the eigenvalues of this larger matrix?</summary>

All zero, although it does exactly the same as before. The ring itself has 1 and −0.5 ± 0.87i. So an eigenvalue can belong to the drawing instead of what the network does. Ask of every measurement whether it survives a redraw.

</details>

<details><summary>Two neurons send, and one listens and adds. It says 3. What do you know about the two? And if another neuron listens to them in a different mix?</summary>

Only their sum. With a second, different mix, you know both. So a single listener always loses something, but several together don't have to.

</details>

<details><summary>By hand: in the first network of chapter 1, x₁ is 1 and x₂ is 2. What does y say? What would it say without the bend in the middle? Can you find the second answer in A² alone?</summary>

The wires are x₁ → h₁ (1), x₂ → h₁ (1), x₁ → h₂ (1), x₂ → h₂ (−1), h₁ → y (2) and h₂ → y (1).

```math
h_1 = \underbrace{1\cdot 1}_{\text{from } x_1} + \underbrace{1\cdot 2}_{\text{from } x_2} = 3
\qquad
h_2 = 1\cdot 1 - 1\cdot 2 = -1 \;\xrightarrow{\text{ReLU}}\; 0
```

```math
y = \underbrace{2\cdot 3}_{\text{from } h_1} + \underbrace{1\cdot 0}_{\text{from } h_2} = 6
\qquad
\text{without the bend: } 2\cdot 3 + 1\cdot(-1) = 5
```

A² adds up all routes of two wires. From x₁ to y that's 2·1 + 1·1 = 3, and from x₂ it's 2·1 + 1·(−1) = 1. So y = 3·1 + 1·2 = 5. The 6 only comes from the bend, and no power of A can show it.

</details>

## 2. What small parts do

**Read:** chapters 3 and 4 of [the book](https://claude.ai/artifact/PzLfpwDh8r4TRuXqsp6mbb), about 20 minutes. Then open [the atlas](https://claude.ai/artifact/VxEbzZca5QvoZyokTQ6EE7), pick a signal, and look for the polymer in question.

**You're through when** you can look at a drawing of two monomers and name its family.

<details><summary>A reaches a mixer twice: directly, and one step later through a relay, with a minus sign. A comes on and stays on. What does the mixer say?</summary>

1 for a single step, then 0. It only answers to change. In the atlas: Hold A, under Change detectors.

</details>

<details><summary>A keeper listens to a keeper. You tap A once. What does the second one say?</summary>

0, 1, 2, 3 and so on, one more at every step. The first one holds the tap, and the second one keeps adding it up. In the atlas: Tap A, under Growers.

</details>

<details><summary>Two switches, and each closes the other. A comes on, and B a little later. Who gets through?</summary>

A. B stays shut out for as long as A is on. So the pair remembers who came first. In the atlas: A first, then B as well, under Choosers.

</details>

<details><summary>By hand: a mixer hears A, minus everything it has said so far. A comes on and stays at 1. What does it say in its first 12 steps?</summary>

This is `mixer(A, −keeper(↩mixer))`. With m for the mixer and k for the keeper, both 0 at the start:

```math
m_{t+1} = \underbrace{A_t}_{1} - \underbrace{k_t}_{\text{said so far}}
\qquad
k_{t+1} = \underbrace{k_t}_{\text{holds}} + \underbrace{m_t}_{\text{adds}}
```

The mixer says 1, 1, 0, −1, −1, 0, 1, 1, 0, −1, −1, 0. It never settles, although it's built to cancel A. Each correction comes one step late, so it overshoots, again and again. In the atlas: Hold A, under Ringers. Stop 4 shows why it takes exactly 6 steps.

</details>

## 3. Known networks in these terms

**Read:** chapters 5, 6 and 7 of [the book](https://claude.ai/artifact/PzLfpwDh8r4TRuXqsp6mbb), about 15 minutes. For larger ones such as AlexNet, there's [the network viewer](https://claude.ai/artifact/TcnpX4C3YHmMpTVd1JCX2Z).

**You're through when** you can say of each known network where its memory sits.

<details><summary>You unroll an RNN over ten steps. What kind of network do you get, and what gives away that it was a loop?</summary>

An MLP. What gives it away is that all its layers have the same weights. Let them drift apart, and no loop does the same any more.

</details>

<details><summary>You cut every switch in the small transformer. What's left?</summary>

Three separate networks, one for each token, that never hear of each other. Tokens only speak through switches. You can cut them in chapter 6.

</details>

<details><summary>100 neurons send to 100 others, all of it through 3 neurons in the middle. Seen from end to end, how large is the matrix, and how many independent numbers get through?</summary>

It has 10,000 entries, made by only 600 wires, and 3 numbers get through. A full matrix can hide a thin cable. What counts is its rank.

</details>

<details><summary>By hand: the matrix with the rows (1, 2, 0, 1), (2, 4, 0, 2), (0, 0, 3, 3) and (1, 2, 3, 4) looks nearly full. Which two neurons in the middle do the same job?</summary>

The second row is twice the first, and the last is the first plus the third. So only two mixes are needed:

```math
\begin{bmatrix}1&2&0&1\\2&4&0&2\\0&0&3&3\\1&2&3&4\end{bmatrix}
=
\underbrace{\begin{bmatrix}1&0\\2&0\\0&1\\1&1\end{bmatrix}}_{\text{out of the middle}}
\;
\underbrace{\begin{bmatrix}1&2&0&1\\0&0&3&3\end{bmatrix}}_{\text{into the middle}}
```

That's 10 wires instead of 12. The larger the matrix, the more this saves.

</details>

## 4. How a matrix shows it

**Read:** [the eigenvectors](https://claude.ai/artifact/VEDhjVWRdcy5zo2NnbZMAt), about 10 minutes. You can run each polymer from the questions there.

**You're through when** you can look at the loops of a small polymer and say whether it fades, holds, turns or grows.

<details><summary>Two mixers hear each other. The first also hears A, the second B. You tap A. What does the first one say, and which eigenvalues belong to that?</summary>

1, 0, 1, 0 and so on: an echo. The eigenvalues are λ = 1 and −1, for one pattern that stays and one that flips at every step. In the menu it's `mixer(A, mixer(B, ↩1st mixer))`. The page shows μ = 1 − λ, so 0 and 2.

</details>

<details><summary>You flip the sign of one wire in that loop. What changes?</summary>

Now it says 1, 0, −1, 0 and so on. The eigenvalues are i and −i, a quarter turn at every step. One sign makes a rhythm out of an echo. The page opens with this one.

</details>

<details><summary>mixer(A, relay(A)) lets A through. mixer(A, relay(−A)) only answers to change. Which eigenvalue tells them apart?</summary>

None. There's no loop in either, so both have the same eigenvalues. The difference is in an eigenvector. Loops make the eigenvalues, and routes only show in the eigenvectors.

</details>

<details><summary>By hand: why does the polymer from stop 2, mixer(A, −keeper(↩mixer)), repeat after exactly 6 steps?</summary>

Write what m and k hear as rows:

```math
\begin{bmatrix}m\\k\end{bmatrix}_{t+1}
=
\underbrace{\begin{bmatrix}0&-1\\1&1\end{bmatrix}}_{\mathbf{W}}
\begin{bmatrix}m\\k\end{bmatrix}_{t}
+ \begin{bmatrix}A_t\\0\end{bmatrix}
```

Its eigenvalues λ solve det(**W** − λ**I**) = 0, where **I** is the identity matrix:

```math
\lambda^2 - \lambda + 1 = 0
\quad\Rightarrow\quad
\lambda = \tfrac12 \pm \tfrac{\sqrt3}{2}\,i
= \underbrace{1}_{\text{size}} \cdot \; e^{\pm i\,\cdot\,\overbrace{\scriptstyle 60^\circ}^{\text{turn per step}}}
```

A size of 1 means it neither fades nor grows. And 60° at every step is once around in 6 steps.

</details>

## 5. Which numbers matter

**Read:** [the weights](https://claude.ai/artifact/ANUL8kivsmaNKVDnXqa8sA), about 10 minutes.

**You're through when** you can count the numbers that matter in a small polymer, and say which of them have to be exact.

<details><summary>One neuron hears everything twice as loud, and whoever listens to it listens half as hard. What changes for the rest?</summary>

Nothing. Only the units inside that neuron are different. So the size of a single weight says little: a large one may not matter, and a small one may. If the neuron closes a switch, the level at which that happens has to double too.

</details>

<details><summary>Three loops should hold the number 1. Their strengths are 0.99, 1 and 1.01. What's left after 100 steps?</summary>

0.37, 1 and 2.7. To hold an amount, a loop has to be exact.

</details>

<details><summary>Two switches hold each other shut, as at stop 2. Every weight is off by up to 20%. Do they still know who came first?</summary>

Yes, in all of 200 draws. A closed switch says 0 however strong its wires are, so errors are wiped out at every step. An amount needs exact weights. A choice doesn't.

</details>

<details><summary>By hand: a mixer hears B with strength ½. It also hears A through a relay, with strength 2 into the relay and 3 out of it. Change the units until only one number is left.</summary>

Let the relay speak half as loud: 2 becomes 1, and 3 becomes 6. Then let the mixer speak twice as loud: ½ becomes 1, and 6 becomes 12.

```math
\text{dial} = \frac{\overbrace{2\cdot 3}^{\text{the route of } A}}{\underbrace{1/2}_{\text{the route of } B}} = 12
```

Three weights, but only one number that counts: how much stronger one route is than the other.

</details>

## 6. When two networks are the same

**Read:** [the meanings](https://claude.ai/artifact/UbaRv1WtEckzUoPtpJSw2U), about 5 minutes.

**You're through when** you know what to check before you swap one part for another.

<details><summary>A relay behind a keeper, or a keeper behind a relay. Do they mean the same?</summary>

Yes, for any input. Both say the sum of all that came in, one step later than a keeper alone.

</details>

<details><summary>There are two ways to say "not A": a switch that A closes, and a mixer that subtracts A from 1. Can you swap one for the other?</summary>

Only as long as A is 0 or 1. If A is 2, the switch says 0 and the mixer says −1. Put a keeper in front of both, and the difference shows. Parts can only be swapped safely if they agree on all numbers.

</details>

<details><summary>Two parts each come to rest once their input does. You join them. When can you still count on that for the whole?</summary>

If one feeds the other, or if both are added. Not if you close a loop. Loops are where things get lost, and also where rhythms and memories come from.

</details>

<details><summary>By hand: a change detector listens to a keeper. With z for one step of delay, the keeper is z/(1 − z) and the detector is z − z². What does the pair do?</summary>

```math
\underbrace{\frac{z}{1-z}}_{\text{keeper}} \cdot \underbrace{(z - z^2)}_{\text{detector}}
= \frac{z \cdot z\,(1-z)}{1-z}
= \underbrace{z^2}_{\text{two steps later}}
```

It says what came in, two steps later, and nothing else. The detector undoes what the keeper added up.

</details>

## Side trips

Take one when a question leads there, in any order.

| When you wonder… | Go to |
|---|---|
| Can a part hold something still, whatever pushes against it? | [Control](https://claude.ai/artifact/EpB1HmUDkEst6UDGTausNu) |
| Can a switch be made linear? | [Koopman](https://claude.ai/artifact/CsAKonk6cw2wY9qQkZoN7q) |
| What do eigenvalues say once switches change the matrix? | [Film](https://claude.ai/artifact/BFYgDSKmK46Mugbc8zdrYa) |
| What does a part still know about the past? | [Knowing](https://claude.ai/artifact/U4SjvHyF6KANkcfytTi5CR) |
| What can't be removed by redrawing? | [Holes](https://claude.ai/artifact/KS24cmGR76p2Ss6wJtyEzY) |
| What can a part compute if signals are on or off? | [Machines](https://claude.ai/artifact/V4gKKhKjhXT7P7TrtaPBxL) |
| Are large networks made of such patterns? | [Wavelets](https://claude.ai/artifact/RtCnugnmMj8qHKe2P1Mwhd) |

After two of them, ask what both say in different words.

## Where this leads

The stops are in this order because you need them to take existing networks apart. There are at least four ways in which a large network can hide a small one, and each has a stop that shows how to look past it.

| What hides a part | How to look past it | Where to learn it |
|---|---|---|
| Clutter: small weights that don't matter | Undo the units, then cut what isn't louder than chance | Stop 5 |
| Copies: the same part again and again | Line them up, and take the average | Stops 1 and 3 |
| Disguise: other coordinates | Look from bend to bend, or ask what the part does | Stops 4 and 6 |
| Sharing: many parts on the same neurons | Group neurons that hear the same and are heard by the same | Stop 3 |

[Hide and seek](https://claude.ai/artifact/QJoWJT7rmp72nq5vVzHVN8) lets you try all four. Guess first: what breaks first, the network or the search?
