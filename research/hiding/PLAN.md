# Hide and seek: the plan

Written on 25 December 2026, before anything was computed except how many polymers there are to hide.

**Question.** A small network sits inside a large one. When can it still be found? And does the large one still do its job at that point?

**Why now.** The next goal is to take trained networks apart, into parts that have a name. A trained network looks dense. Before looking for parts there, we should know what our tools find when we know what's inside.

**What is hidden.** Polymers of up to three monomers, of two kinds:

- *straight* ones, without a switch. Their neurons carry amounts. Those that run away are left out
- *on/off* ones, with switches, in which every neuron only ever says 0 or 1. There are 1,665 that say something. A neuron is then on if what it hears adds up to more than ½

**Four ways to hide one**

1. *Clutter.* The part sits among N neurons, with small random weights between all of them. Every neuron also speaks in units of its own, up to ten times larger or smaller.
2. *Repetition.* The part is rolled out over L layers. Each layer has its neurons in another order, and its own random errors on every weight.
3. *Disguise.* A straight part is seen in turned coordinates. An on/off neuron can't be turned, because its response only works along its own axis.
4. *Sharing.* A team of neurons plays each neuron of a part, and every neuron plays in several teams. Many parts share one network that way, and only a few of them are busy at a time.

**What is measured,** at rising strength

- *Works:* the large network says what the part alone would say, within 10%.
- *Found:* a search gets the large network and brings back the right part, with all its wires and signs, so that it can be looked up by name. It may use the weights, how each neuron responds, where signals come in and where the answer is read. For sharing there are two searches: one that only sees the weights between the neurons, and one that watches them at work.
- *Proof:* the small network that was found says the same as the large one, on new signals.

**What I expect**

1. Clutter hides nothing. In N neurons, the largest of all N² random weights is only about 2√(ln N) times the typical one. That's 5 for a thousand neurons. So a wire stands out until the clutter is about a sixth of its size, in a network of any size. Parts that carry amounts break long before that, those that hold them first. On/off parts break at about the same point where they can't be found any more.
2. Repetition helps. The average over L copies has √L times less clutter. At some point, the copies can't be lined up any more, and then more of them don't help.
3. A turn hides the wiring from a search for large weights. But what the part does is still there, and that gives its name in every case. The coordinates in which the matrix has the fewest wires give the original wiring back in more than half of the cases.
4. Sharing is the hard one. From the weights alone, teams can be found while there are fewer of them than neurons. Watching the network at work helps beyond that, until the network itself stops working.

**What would prove it wrong.** A network that still works, in which none of these searches finds the part.

**Left out on purpose.** Trained networks. What training does to a network may not look like any of the four.
