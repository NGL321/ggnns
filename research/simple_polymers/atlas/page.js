const FAMILIES = {
  Holders: "A tap leaves something behind that stays the same.",
  "Gated holders": "They hold, and a second signal decides what gets stored or read.",
  Echoes: "A tap goes round and round, and a signal that stays on piles up.",
  Growers: "A tap keeps growing, by the same amount every time.",
  Ringers: "A tap leaves something that goes back and forth, and nothing piles up.",
  Clocks: "They go back and forth on their own, as long as they get a steady push.",
  "Change detectors": "They answer when a signal comes on, and go quiet while it stays on.",
  Choosers: "With both signals on, whichever came first wins.",
  Gates: "One signal decides whether the other is heard.",
  Combiners: "Signals pass through, get added up, and are gone.",
  "Run away": "A single tap keeps growing, faster and faster.",
};
const element = (id) => document.getElementById(id);

for (const kind of ["relay", "mixer", "switch", "keeper", "turner"]) {
  element("legend").insertAdjacentHTML("beforeend", `<li><i style="background:var(--${kind})"></i>${kind}</li>`);
}
for (const name of Object.keys(SIGNALS)) element("signal").add(new Option(name));

function describe({ kinds, shape }) {
  return `${kinds[1]} and ${kinds[0]}, ${shape}`;
}

function show() {
  const signal = SIGNALS[element("signal").value];
  const [shape, monomer] = [element("shape").value, element("monomer").value];
  const fits = (one) => (!shape || one.shape === shape) && (!monomer || one.kinds.includes(monomer));
  const sections = Object.entries(FAMILIES).map(([family, about]) => {
    const members = POLYMERS.filter((one) => one.family === family && fits(one));
    if (!members.length) return "";
    const cards = members.map((one) => `<div class="card" role="group" aria-label="${describe(one)}">${drawPolymer(one)}${drawResponse(simulate(one, signal))}</div>`);
    return `<section><h2>${family}<span class="count">${members.length}</span></h2><p>${about}</p><div class="cards">${cards.join("")}</div></section>`;
  });
  element("families").innerHTML = sections.join("") || "<section><p>No polymer fits both choices.</p></section>";
}

for (const id of ["signal", "shape", "monomer"]) element(id).addEventListener("change", show);
show();
