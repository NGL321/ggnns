const element = (id) => document.getElementById(id);
const ORDER = ["Holders", "Gated holders", "Echoes", "Growers", "Ringers", "Clocks", "Change detectors", "Choosers", "Gates", "Combiners", "Run away"];
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const now = { polymer: 0, count: "once", chosen: 0, level: 0, signal: 0, timer: 0 };

const current = () => POLYMERS[now.polymer];
const found = () => current().degrees[now.count];
const once = () => now.count === "once";

function fillMenu() {
  const group = (label, members) => {
    const box = Object.assign(document.createElement("optgroup"), { label: `${label} (${members.length})` });
    box.append(...members.map((one) => new Option(one.name, POLYMERS.indexOf(one))));
    return box;
  };
  const alone = POLYMERS.filter((one) => one.monomers.at(-1) === 0);
  const joined = POLYMERS.filter((one) => one.monomers.at(-1) === 1);
  element("polymer").append(group("One monomer", alone));
  for (const family of ORDER) element("polymer").append(group(family, joined.filter((one) => one.family === family)));
  element("polymer").append(group("Tick only while a signal is held", POLYMERS.filter((one) => one.held)));
}

/* The pattern after some steps, starting from the chosen one. */
function patternAt(one, level, time) {
  const value = pair(one.value);
  const calmTime = time * 0.4;
  const fade = Math.exp(-value[0] * calmTime);
  const whole = once() ? null : [fade * Math.cos(-value[1] * calmTime), fade * Math.sin(-value[1] * calmTime)];
  let state = one.vectors[0].map(() => [0, 0]);
  for (let back = 0; back <= level && (back <= time || !once()); back++) {
    const weight = once()
      ? times([choose(time, back), 0], power(stepOf(value), time - back))
      : times([calmTime ** back / [1, 1, 2, 6, 24][back], 0], whole);
    state = state.map((sum, place) => plus(sum, times(weight, pair(one.vectors[level - back][place]))));
  }
  return state;
}

function stop() {
  clearInterval(now.timer);
  now.timer = 0;
  element("play").textContent = "Run it";
}

function play() {
  if (now.timer) {
    stop();
    return showPattern();
  }
  const one = found()[now.chosen];
  const gone = once() && size(stepOf(one.value)) < 1e-3;
  const last = gone ? now.level + 2 : 12;
  const moments = [...Array(last + 1).keys()].map((time) => patternAt(one, now.level, time));
  const largest = Math.max(...moments.flat().map(size));
  let time = 0;
  const tick = () => fillPattern(element("drawing"), moments[time++ % moments.length], largest);
  tick();
  now.timer = setInterval(tick, calm.matches ? 1200 : 620);
  element("play").textContent = "Stop";
}

function showPattern() {
  const one = found()[now.chosen];
  const vector = one.vectors[now.level];
  const turns = Math.abs(pair(one.value)[1]) > 1e-6;
  element("drawing").innerHTML = drawPattern(current(), vector, turns);
  fillPattern(element("drawing"), vector.map(pair), Math.max(...vector.map(size)));
}

function showChips() {
  element("chips").innerHTML = found().flatMap((one, index) => one.vectors.map((_, level) => {
    const [few] = describePattern(current(), now.count, one, level);
    const on = index === now.chosen && level === now.level;
    return `<button type="button" class="${level ? "gap" : ""}" data-chosen="${index}" data-level="${level}" aria-pressed="${on}"><b>${say(one.value)}</b><small>${few}</small></button>`;
  })).join("");
  element("chips").querySelector("[aria-pressed=true]").scrollIntoView?.({ block: "nearest", inline: "nearest" });
}

function showAnswer() {
  const polymer = current();
  const bends = polymer.kinds.includes("switch");
  const possible = once() && !bends;
  element("answers").hidden = !possible;
  element("answer").innerHTML = "";
  if (!possible) {
    element("answernote").textContent = bends && once()
      ? "With a switch, the patterns don’t add up to what the polymer does."
      : "Only degrees that count each neuron once describe what the polymer does, step by step.";
    return;
  }
  const names = polymer.names.slice(0, polymer.signals);
  element("answers").innerHTML = names.map((name, place) => `<button type="button" data-signal="${place}" aria-pressed="${place === now.signal}">${name}</button>`).join("");
  const [picture, none] = drawAnswer(polymer, now.chosen, now.signal);
  element("answer").innerHTML = picture;
  element("answernote").textContent = none
    ? "This eigenvector has no part in the answer. The others add up to the line."
    : "Yellow is this eigenvector’s part. All parts together make the line.";
}

function show() {
  stop();
  const polymer = current();
  const one = found()[now.chosen];
  element("polymer").value = now.polymer;
  element("family").textContent = `${polymer.family}${polymer.held ? ", but ticks while a signal is held" : ""}`;
  showPattern();
  showChips();
  element("meaning").textContent = describePattern(polymer, now.count, one, now.level)[1];
  element("bends").hidden = !polymer.kinds.includes("switch");
  setTex(element("equation"), equation(polymer, now.count, one, now.level));
  element("plane").innerHTML = drawPlane(found().flatMap((some) => some.vectors.map(() => some.value)), found().slice(0, now.chosen).reduce((sum, some) => sum + some.vectors.length, 0), once());
  showAnswer();
}

/* Start with the pattern that says the most: one that stays by itself, or else one that lasts, turns or grows. */
function startWith(index) {
  Object.assign(now, { polymer: index, chosen: 0, level: 0, signal: 0 });
  const { signals } = current();
  const tests = [
    (one) => size(one.value) < 1e-3 && one.vectors[0].slice(0, signals).every((value) => size(value) < 1e-3),
    (one) => size(one.value) > 1e-3 && size(stepOf(one.value)) > 1e-3,
  ];
  const telling = once() ? tests.map((test) => found().findIndex(test)).find((place) => place >= 0) : 0;
  now.chosen = telling ?? 0;
  show();
}

function showByName(name) {
  startWith(POLYMERS.findIndex((one) => one.name === name));
  element("explorer").scrollIntoView({ behavior: calm.matches ? "auto" : "smooth" });
}

element("polymer").addEventListener("change", (event) => startWith(Number(event.target.value)));
for (const [id, by] of [["before", -1], ["after", 1]]) {
  element(id).addEventListener("click", () => {
    const options = [...element("polymer").options];
    const next = (element("polymer").selectedIndex + by + options.length) % options.length;
    startWith(Number(options[next].value));
    element("polymer").selectedIndex = next;
  });
}
for (const radio of document.querySelectorAll("[name=count]")) {
  radio.addEventListener("change", () => {
    now.count = radio.value;
    startWith(now.polymer);
  });
}
element("chips").addEventListener("click", (event) => {
  const chip = event.target.closest("button");
  if (!chip) return;
  Object.assign(now, { chosen: Number(chip.dataset.chosen), level: Number(chip.dataset.level) });
  show();
});
const pickPoint = (event) => {
  const point = event.target.closest("[data-first]");
  if (!point || (event.type === "keydown" && !["Enter", " "].includes(event.key))) return;
  event.preventDefault();
  const places = found().flatMap((one, index) => one.vectors.map((_, level) => [index, level]));
  [now.chosen, now.level] = places[point.dataset.first];
  show();
};
element("plane").addEventListener("click", pickPoint);
element("plane").addEventListener("keydown", pickPoint);
element("answers").addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (!button) return;
  now.signal = Number(button.dataset.signal);
  showAnswer();
});
element("play").addEventListener("click", play);
for (const button of document.querySelectorAll("[data-show]")) button.addEventListener("click", () => showByName(button.dataset.show));

fillMenu();
startWith(POLYMERS.findIndex((one) => one.name === "mixer(A, mixer(B, −↩1st mixer))"));
