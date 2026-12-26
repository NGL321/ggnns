/* A level and a swing come in as one signal. A keeper and a turner hear the same error. What does each of them end up with? */
const [NEW_LEVEL, NEW_SWING, PART_STEPS] = [44, 84, 124];
const levelAt = (t) => (t < NEW_LEVEL ? 0.5 : -0.3);
const swingAt = (t) => (t < NEW_SWING ? 0.35 : 0.8) * [0.7, 0.7, -0.7, -0.7][t % 4];

function startParts() {
  const { world, polymer, keeper, turner } = PARTS;
  const film = filmOf(world, polymer, (t) => levelAt(t) + swingAt(t), { steps: PART_STEPS });
  const steps = film.off.map((_, t) => t);
  // what a monomer says goes through the mixer, so it arrives one step later
  const says = ([neuron, strength]) => steps.map((t) => (t ? -strength * film.inside[t - 1][neuron] : 0));
  const marks = [[NEW_LEVEL, "new level"], [NEW_SWING, "new swing"]];
  const charts = {
    comes: [{ values: film.outside, color: "var(--ink)" }],
    level: [{ values: steps.map(levelAt), color: "var(--pick)", width: 5 }, { values: says(keeper), color: "var(--pos)", width: 1.8 }],
    swing: [{ values: steps.map(swingAt), color: "var(--pick)", width: 5 }, { values: says(turner), color: "var(--pos)", width: 1.8 }],
    left: [{ values: film.off, color: "var(--ink)" }],
  };
  for (const [id, lines] of Object.entries(charts)) byId(id).innerHTML = drawLines(lines, { tall: 100, marks, name: byId(id).previousElementSibling.textContent });
  byId("partsdrawing").innerHTML = drawPolymer(polymer, { labels: true });
}
