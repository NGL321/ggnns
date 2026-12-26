/* Choose a world, a polymer and a push from outside, and see whether the world stays where it should. */
const holding = { world: 0, polymer: 1, push: "steady", cut: false };
const BEGINS = 45;
const CUT_AT = 165;
const STEPS = 235;

function showHold(changed = {}) {
  Object.assign(holding, changed);
  if (changed.world !== undefined) {
    byId("controller").innerHTML = WORLDS[holding.world].polymers.map((one, place) => `<option value="${place}">${one.name}</option>`).join("");
    holding.polymer = Math.min(1, WORLDS[holding.world].polymers.length - 1);
  }
  const world = WORLDS[holding.world];
  const polymer = world.polymers[holding.polymer];
  byId("controller").value = holding.polymer;
  pressOne(document.querySelectorAll("[data-push]"), (button) => button.dataset.push === holding.push);
  byId("cut").setAttribute("aria-pressed", String(holding.cut));
  byId("holddrawing").innerHTML = drawPolymer(polymer, { labels: true });
  byId("worldsays").textContent = world.says;
  const outside = (t) => (t < BEGINS ? 0 : OUTSIDE[holding.push](t - BEGINS));
  drawHold(filmOf(world, polymer, outside, { steps: STEPS, cut: holding.cut ? CUT_AT : Infinity }));
}

function drawHold(film) {
  const marks = [...(holding.push === "nothing" ? [] : [[BEGINS, "push begins"]]), ...(holding.cut ? [[CUT_AT, "cut off"]] : [])];
  byId("off").innerHTML = drawLines([{ values: film.off, color: "var(--ink)", width: 2.4 }], { marks, name: "How far the world is off", least: 0.5 });
  const pushes = [
    { values: film.outside, color: "var(--pick)", width: 5 },
    { values: film.own.map((value) => -value), color: "var(--pos)", width: 1.8 },
  ];
  byId("pushes").innerHTML = drawLines(pushes, { marks, name: "The push from outside, and what the polymer pushes against it" });
  byId("holdsays").innerHTML = judgeFilm(film);
}

/* What the film shows, in words. */
function judgeFilm({ off, own, outside }) {
  const most = (values, to) => Math.max(...values.slice(to - 20, to).map(Math.abs));
  const [before, end] = [most(off, CUT_AT), most(off, STEPS)];
  const none = (value) => value < 0.02;
  const left = end > 0.3 && end > 1.25 * before ? "<b>The world gets away.</b>" : "<b>Something is left.</b> The world never gets back to where it should be.";
  if (holding.push === "nothing") return none(before) ? "After the kick, the world comes back to rest." : left;
  if (!holding.cut) return none(end) ? "<b>The push is canceled completely.</b> Nothing is left." : left;
  if (!none(before)) return "It hadn’t canceled the push before it was cut off.";
  if (!none(most(own.map((push, t) => push + outside[t]), STEPS))) return "<b>Cut off, it loses the push.</b>";
  return `<b>It goes on without hearing anything.</b> It has a model of the push inside.${none(end) ? "" : " But in this world, even the smallest error grows, so nobody can hold it for long without looking."}`;
}

function startHold() {
  byId("world").innerHTML = WORLDS.map((world, place) => `<option value="${place}">A world that ${world.name}</option>`).join("");
  byId("world").addEventListener("change", (event) => showHold({ world: Number(event.target.value) }));
  byId("controller").addEventListener("change", (event) => showHold({ polymer: Number(event.target.value) }));
  for (const button of document.querySelectorAll("[data-push]")) button.addEventListener("click", () => showHold({ push: button.dataset.push }));
  byId("cut").addEventListener("click", () => showHold({ cut: !holding.cut }));
  showHold({ world: 0 });
}
