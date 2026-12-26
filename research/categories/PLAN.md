# Redrawing polymers: the plan

Written on 25 December 2026, before anything was computed.

**Question.** A polymer is a picture, and what it does is its meaning. When do two pictures mean the same? Is there a short list of redrawing rules that explains every case? And what survives when polymers are built into something larger?

**Setting.** All 23,809 polymers, started at 0. A switch is strictly on or off.

**What is measured**

1. *Same meaning.* Two polymers mean the same if they say the same whatever comes in. Here that's any whole numbers, because inside a larger polymer, that's what they'd hear. How many different meanings are there? And how many more pairs agree if A and B are only on or off?
2. *Rules.* Without switches, a complete list of rules is known ([Bonchi, Sobociński and Zanasi](https://doi.org/10.1145/2676726.2676993), and [Baez and Erbele](https://doi.org/10.70930/tac/d5nq5dv8)). For piecewise-linear parts without memory, too ([Boisseau and Piedeleu](https://arxiv.org/abs/2111.03956)). For switches with delays and loops, I'll write down rules one by one, bring every polymer into its simplest form, and count how many pairs with the same meaning end up as the same picture. Whatever is left shows which rule is missing.
3. *The whole from its parts.* Which properties of two polymers are kept if one feeds the other, if they're added, or if a loop is closed? For each property and each way of joining: always, or the smallest counterexample.

**The guess.** Fewer than ten rules explain more than 99% of all pairs.

**What would prove it wrong.** Many unexplained pairs that need a new rule each.

**Left out on purpose.** Everything that the other explorations found.
