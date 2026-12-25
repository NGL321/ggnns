/* Pick a hole, and see what a loop and what two routes make of it. */
const chosen = { what: "loop", delay: 1, sign: 1 };
const STEPS = 22;
let turning = null;

const hears = (name, steps = STEPS) => [...Array(steps)].map((_, step) => ((name === "tap" ? step === 1 : step >= 1) ? 1 : 0));

/* What the steady push does on its own is taken away, so that only the answer to the signal is left. */
function answerTo(polymer, name) {
  const asA = polymer.wires.some(([source]) => source === "A");
  const run = (signal) => runPolymer(polymer, signal.map((on) => (asA ? [on, 0] : [0, on]))).map((all) => all[0][0]);
  const silent = run(hears(name).map(() => 0));
  return run(hears(name)).map((value, step) => value - silent[step]);
}

function sayHole({ what, delay, sign }) {
  if (what === "loop") {
    const back = delay === 1 ? "after every step" : `every ${delay} steps`;
    return sign > 0
      ? `What goes in comes back ${back}, unchanged. So it stays forever, and a held signal piles up.`
      : `What goes in comes back ${back}, upside down. It takes two rounds, ${2 * delay} steps, to be the same again. So it rings, and a held signal never piles up.`;
  }
  if (!delay) return "The signal arrives twice at the same moment, so it counts double.";
  const apart = plural(delay, "step");
  return sign > 0
    ? `The signal arrives twice, ${apart} apart, and adds up. A signal that flips every ${apart} cancels itself out.`
    : `The signal arrives twice, ${apart} apart, the second time upside down. A signal that stays the same cancels itself out, so it only shows when it comes on.`;
}

function showHole() {
  const hole = HOLES.find((one) => one.what === chosen.what && one.delay === chosen.delay && one.sign === chosen.sign);
  pressOne(document.querySelectorAll("#hole [data-key]"), ({ dataset }) => String(chosen[dataset.key]) === dataset.value);
  clearInterval(turning);
  byId("ring").hidden = chosen.what !== "loop" || !hole;
  if (!hole) {
    const reason = chosen.delay ? "No polymer of up to three monomers has only this hole." : chosen.what === "loop" ? "A loop takes at least one step." : "Two opposite routes of the same length cancel each other completely.";
    byId("holesays").textContent = reason;
    for (const id of ["holecount", "holeexample", "holetraces"]) byId(id).innerHTML = "";
    return;
  }
  const [example] = hole.examples;
  byId("holesays").textContent = sayHole(chosen);
  byId("holecount").textContent = `${plural(hole.count, "polymer has", "polymers have")} this hole and no other. This is ${example.name}.`;
  byId("holeexample").innerHTML = drawPolymer(example, { labels: true });
  byId("holetraces").innerHTML = ["tap", "hold"].map((name) => `<div><h3>${name === "tap" ? "Its answer to a tap" : "To a held signal"}</h3><div class="chart">${drawTrace(answerTo(example, name), { marks: hears(name) })}</div></div>`).join("");
  if (chosen.what === "loop") turnRing();
}

function turnRing() {
  let held = [1, ...Array(chosen.delay - 1).fill(0)];
  const show = () => (byId("ring").innerHTML = drawRing(chosen.delay, chosen.sign, held));
  show();
  if (matchMedia("(prefers-reduced-motion:reduce)").matches) return;
  turning = setInterval(() => {
    held = [held.at(-1) * chosen.sign, ...held.slice(0, -1)];
    show();
  }, 700);
}

function startHoles() {
  for (const button of document.querySelectorAll("#hole [data-key]"))
    button.addEventListener("click", ({ currentTarget: { dataset } }) => {
      chosen[dataset.key] = dataset.key === "what" ? dataset.value : Number(dataset.value);
      showHole();
    });
  showHole();
}
