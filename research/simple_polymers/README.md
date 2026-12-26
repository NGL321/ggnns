# Simple polymers

What can you build from two or three monomers, and do the results fall into families? This experiment builds every polymer of that size, runs each one, and sorts them by what they do.

> **Correction, 25 December 2026.** A control has a weight of −20 here, so one below zero pushes its switch further open. A switch is meant to be on or off. With strict switches (`strict=True` in `behaviors.py`), 3,031 of the 15,899 polymers with a switch land in another family, and "Run away" shrinks from 1,792 of them to 311. Polymers without a switch aren't affected. The numbers and the atlas below still use −20.

- `python census.py` builds and tests them, and prints the counts below.
- `python wobble.py` checks which memories survive weights that are a little off.
- `python build_atlas.py` writes `atlas/index.html`, a page where you can compare all polymers of two monomers.

## How it works

1. **Build.** The five elementary monomers (relay, mixer, switch, keeper, turner), joined in every possible way. A monomer hears a signal A, a signal B, a steady push, or another monomer. All weights are 1 or −1, except the control of a switch, which is −20. Only switches bend.
2. **Test.** Tap a signal, hold it, do the same while the other signal is on, play them in both orders, and play nothing.
3. **Drop repeats.** If a polymer turns the same signals into the same output as a smaller one, or as an earlier one of its size, it isn't new. It may be late or upside down.
4. **Sort.** `behaviors.py` lists the behaviors, and `families.py` turns them into families.

## What came out

| Monomers | Polymers | Do something new |
|---|---|---|
| 1 | 12 | 7 |
| 2 | 422 | 149 |
| 3 | 23,375 | 6,083 |

The 149 new ones with two monomers:

| Family | What it does | Line | Two routes | Loop |
|---|---|---|---|---|
| Combiners | signals pass through and are gone | 12 | 14 | 8 |
| Ringers | a tap goes back and forth | 12 | 9 | 11 |
| Gates | one signal decides whether the other is heard | 9 | 10 | 6 |
| Run away | a tap grows faster and faster | | | 17 |
| Change detectors | they answer only when something changes | | 8 | 3 |
| Clocks | they go back and forth on their own | 3 | | 6 |
| Holders | a tap leaves something that stays | 6 | 2 | 1 |
| Echoes | a tap goes round and round and piles up | 1 | | 6 |
| Gated holders | one signal decides what is kept | 2 | | |
| Growers | a tap keeps growing by the same amount | 2 | | |
| Choosers | whichever signal came first wins | | | 1 |

**A line passes on, two routes compare, a loop creates.** In a line, a polymer only has the behaviors of its monomers, apart from piling up when one monomer that holds feeds another. (With three monomers, 5 of 2,690 lines are different again: a keeper on a control can count, and open or close a switch after a while.) Most change detectors have two routes. Clocks without a turner, echoes and choosers need a loop.

**In a loop without a keeper, a turner or a control, the sign decides.** Of the 36 with two monomers that push on, 25 echo. Of the 29 that push back, 24 ring or keep time.

**Only one of them can choose:** two switches that close each other. It is also the one memory that always survives weights that are up to 5% off.

**No behavior appears without its parts.** The rules in `rules.py` hold for every polymer of two or three monomers that shows the behavior.

## What it can't tell

- The tests only find behaviors that they look for.
- Weights have one size each. Other sizes can fade, or grow, or do something else.
- Polymers have at most two signals, and one monomer is read out.
