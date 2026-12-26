/* One polymer and all that was measured about it. */
const TALLY_OF = {
  none: "No signal ever makes a difference.",
  window: ({ limit }) => `A window: a signal matters for ${limit === 1 ? "one step" : `at most ${limit} steps`}, and never after that.`,
  modes: ({ situations }) => `Modes: it’s always in one of ${situations} situations, but there’s no limit on how long a signal can matter.`,
  "since a reset": "Since a reset: there are ever more situations, but something keeps wiping the memory, so the bits level off.",
  tally: "A tally: something is counted, so the bits grow like the logarithm of time.",
  recording: "A recording: the order of the signals is kept, so every step adds bits.",
};
const MATTERS = {
  "the latest": "The latest signals matter most.",
  "all alike": "All signals matter about alike, however old they are.",
  "the first": "The first signals matter most.",
  "": "After 20 steps, no signal makes a difference any more.",
};
let shownPolymers = POLYMERS;

function showPolymer(number) {
  const one = shownPolymers[(number + shownPolymers.length) % shownPolymers.length];
  byId("polymer").value = String(shownPolymers.indexOf(one));
  byId("drawing").innerHTML = drawPolymer(one, { labels: true });
  const text = TALLY_OF[one.memory];
  byId("memorysays").textContent = typeof text === "string" ? text : text(one);
  byId("bits").innerHTML = drawBits(one.bits);
  byId("flips").innerHTML = drawPast(one.flips, { name: "How often a flip changes the readout", unit: "%" });
  byId("flipsays").textContent = MATTERS[one.matters];
  const most = Math.max(0.05, ...one.read.A, ...one.read.B);
  byId("read").innerHTML = drawPast(one.read, { most, name: "Bits that one signal tells about the readout", unit: "bits" });
  byId("shares").innerHTML = drawShares(one);
}

function chooseKind(kind) {
  shownPolymers = kind ? POLYMERS.filter(({ memory }) => memory === kind) : POLYMERS;
  pressOne(document.querySelectorAll("[data-kind]"), (button) => button.dataset.kind === kind);
  byId("polymer").replaceChildren(...shownPolymers.map(({ name }, place) => new Option(name, place)));
  showPolymer(0);
}

function goTo(name) {
  chooseKind("");
  showPolymer(POLYMERS.findIndex((one) => one.name === name));
  byId("explorer").scrollIntoView({ behavior: "smooth" });
}

function startExplorer() {
  byId("polymer").addEventListener("change", ({ target }) => showPolymer(Number(target.value)));
  byId("before").addEventListener("click", () => showPolymer(Number(byId("polymer").value) - 1));
  byId("after").addEventListener("click", () => showPolymer(Number(byId("polymer").value) + 1));
  for (const button of document.querySelectorAll("[data-kind]")) button.addEventListener("click", () => chooseKind(button.dataset.kind));
  for (const button of document.querySelectorAll("[data-show]")) button.addEventListener("click", () => goTo(button.dataset.show));
  chooseKind("");
  showPolymer(POLYMERS.findIndex(({ name }) => name === "mixer(A, switch(↩mixer, B))"));
}
