# Polymers as controllers: the plan

Written on 25 December 2026, before anything was computed.

**Question.** What can small polymers steer, see, predict and hold? And does a polymer that does this well have a model of its world inside?

**Why now.** The other explorations ask what a polymer does with what comes in. Here, the polymer is in a loop with something outside of itself: it reads one number from a small world, and acts on it with another one. That's one sensor and one actuator.

**Setting.** All wirings of up to three monomers. Weights are free, because a controller with weights of 1 and −1 nearly always swings forever: every signal is one step late, and a push back at full strength comes too late. Keepers and turners are exact inside. A switch is on or off.

**What is measured**

1. *Steer and see.* For polymers without a switch: how much of the inner state can A and B move, and how much of it shows in the readout (Kalman's two tests)? Once with weights of 1 and −1, and once with random ones.
2. *Predict it away.* Which polymers go silent for everything of a kind that can be predicted, and still answer when something changes? Kinds: a constant, a ramp, and swings of 2, 3, 4 and 6 steps, each of any size. With random weights, only those are left that do it because of how they're wired.
3. *Guess through noise.* A hidden value wanders, swings, or drifts, and A is a noisy reading of it. How close does each wiring come to the best possible guess, the Kalman filter, with its best weights?
4. *Hold a world.* Five worlds: one that does what it's told, one that adds up pushes, one that swings, one with a mass, and one that runs away. A reads the world, B is the goal, and the readout pushes. Can the wiring, with some weights, bring the world to the goal? Also against an unknown steady push, or one that swings?
5. *Is there a model inside?* When a controller has reached its goal, it's cut off from the world and told that everything is fine. Does it go on doing exactly what the world needs?

**What I expect**

1. With random weights, whatever is connected can be steered and seen. With 1 and −1, some of it hides behind routes that cancel.
2. Only polymers with a keeper in a loop predict every constant away with weights that aren't exact. For swings of 4 steps, it takes a turner. Swings of 2, 3 and 6 steps can't be predicted away by any of them, because no monomer has that rhythm exactly.
3. The best guessers for a wandering value are a keeper that hears its own error, and for a swinging one, a turner that does.
4. Every controller that holds its goal exactly against an unknown steady push has a keeper between what it reads and what it does. This is the internal model principle of [Francis and Wonham](https://doi.org/10.1016/0005-1098%2876%2990006-6).
5. Three monomers are enough for the first three worlds, but not for the last two.

**What would prove it wrong.** A wiring without a keeper that holds its goal exactly against any steady push, for a whole range of weights. Or a good controller that stops doing the right thing as soon as it's cut off.

**Left out on purpose.** Everything that the other explorations found.
