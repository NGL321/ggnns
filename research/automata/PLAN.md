# Polymers as machines: the plan

Written on 25 December 2026, before anything was computed.

**Question.** A polymer hears one of four things at every step (nothing, A, B, or both) and says something. That's an automaton. Which machines can be built from up to three monomers, and what are the smallest parts that all of them are made of? The guess to test: the monomers play the role that prime numbers play for whole numbers.

**Setting.** All 23,809 polymers, started at 0. A switch is strictly on or off.

**What is measured**

1. *The smallest machine.* Two states are one if no future tells them apart. How many polymers are machines with a fixed number of states, and how many different machines are there?
2. *What question it answers.* A machine with two states keeps one yes or no about the past. Each of the four signals can keep it, set it, reset it or flip it, so there are 256 such machines. Which of them are polymers?
3. *The primes.* [Krohn and Rhodes](https://doi.org/10.1090/s0002-9947-1965-0188316-1) proved that every finite machine is a cascade of two kinds of parts: flip-flops, which can be set and reset, and machines that run through a simple group, such as counting around a circle with a prime number of steps. Which groups turn up, and which monomers does it take?
4. *Machines that never end.* The others have ever more states. How many counters does it take to describe them? The number of states after t steps grows like t for one counter, like t² for two, and faster than any power if the machine keeps a whole record.

**What would prove the guess wrong.** If one of the monomers isn't needed for any prime, or if a prime needs more than one of them.

**Left out on purpose.** Families, shapes, eigenvalues, information and Koopman matrices.
