/* A small world with a polymer that reads it and pushes it. A world is {moves, pushed, shown}, as in worlds.py. */
const shows = ({ shown }, state) => shown[0] * state[0] + shown[1] * state[1];
const moveWorld = ({ moves, pushed }, [first, second], push) => [
  moves[0][0] * first + moves[0][1] * second + pushed[0] * push,
  moves[1][0] * first + moves[1][1] * second + pushed[1] * push,
];

/* Pushes from outside. They begin at step 0. */
const swingOf4 = (t) => 0.6 * [1, 0.5, -1, -0.5][t % 4];
const OUTSIDE = {
  nothing: () => 0,
  steady: () => 0.6,
  growing: (t) => 0.2 + t * 0.012,
  "4 steps": swingOf4,
  both: (t) => 0.4 + 0.7 * swingOf4(t),
  "6 steps": (t) => 0.6 * Math.cos((2 * Math.PI * t) / 6),
};

/* What happens over some steps: how far the world is off, the push from outside at each step, and the polymer's push at the
   same step. The world gets a kick at step 4. From `cut` on, the polymer hears 0, whatever the world does. `inside` has
   what every neuron of the polymer says. */
function filmOf(world, polymer, outside, { steps, cut = Infinity } = {}) {
  const run = new Run(polymer, polymer.strengths);
  const film = { off: [], outside: [], own: [], inside: [] };
  let [state, own] = [[0, 0], 0];
  for (let t = 0; t < steps; t++) {
    if (t === 4) state = [state[0] + 1, state[1]];
    const reading = t < cut ? shows(world, state) : 0;
    const push = outside(t);
    film.off.push(shows(world, state));
    film.outside.push(push);
    film.own.push(own);
    film.inside.push([...run.now.subarray(0, run.count)]);
    state = moveWorld(world, state, own + push);
    own = run.step([reading, 0]);
  }
  return film;
}
