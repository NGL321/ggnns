/* One polymer as a machine: its states, where each setting leads, and what it's made of. */
const walk = { machine: null, state: 0, before: -1, setting: -1, count: 0, said: [], playing: null };
const SHOWN = 24;

function hear(setting) {
  walk.before = walk.state;
  walk.state = walk.machine.leads[walk.state][setting];
  walk.setting = setting;
  walk.count++;
  walk.said.push(walk.machine.says[walk.state]);
  if (walk.said.length > SHOWN) walk.said.shift();
}

function showWalk() {
  byId("moves").innerHTML = SETTING_NAMES.map((name, setting) => `<button type="button" class="move" data-send="${setting}" data-active="${setting === walk.setting}"><b>${name}</b>${drawMoves(walk.machine, setting, { now: walk.state, before: setting === walk.setting ? walk.before : -1 })}</button>`).join("");
  byId("trace").innerHTML = drawTrace([...walk.said, ...Array(SHOWN - walk.said.length).fill(0)]);
}

const listed = (words) => (words.length < 2 ? words.join("") : `${words.slice(0, -1).join(", ")} and ${words.at(-1)}`);

function partsOf({ forgets, circles, unbreakable }) {
  if (forgets === 0) return "It never says anything new, so it’s a machine with one state.";
  if (forgets) return `<b>Resets only.</b> After ${plural(forgets, "step")}, nothing is left of what came before.`;
  if (unbreakable.length) return `<b>A part that can’t be taken apart.</b> Signals put some of its states in any order: a group with ${Math.max(...unbreakable).toLocaleString("en-US")} elements that isn’t made of circles.`;
  if (circles.length) return `<b>Circles.</b> Some states take turns, and that never dies out by itself. ${circles.length > 1 ? `Their prime parts are circles of ${listed(circles)}.` : `Its prime part is a circle of ${circles[0]}.`}`;
  return "<b>Holds.</b> Some states stay apart for as long as nothing wipes them out.";
}

function slowTable({ leads, says }) {
  const text = (state) => (says[state].length > 1 ? `${minus(says[state].join(" "))} …` : minus(says[state][0]));
  if (new Set(leads.map((one) => one.join())).size === 1 || leads.length === 1)
    return `<table class="slow"><tbody>${SETTING_NAMES.map((name, setting) => `<tr><td>${name}</td><td><b>${text(leads[0][setting])}</b></td></tr>`).join("")}</tbody></table>`;
  const head = `<tr><th>Situation</th>${SETTING_NAMES.map((name) => `<th>${name}</th>`).join("")}</tr>`;
  const rows = leads.map((next, state) => `<tr><td>${state + 1}</td>${next.map((after) => `<td><b>${text(after)}</b> <small>${after === state ? "stays" : `→ ${after + 1}`}</small></td>`).join("")}</tr>`);
  return `<table class="slow wide"><thead>${head}</thead><tbody>${rows.join("")}</tbody></table>`;
}

function pick(number) {
  const one = POLYMERS[(number + POLYMERS.length) % POLYMERS.length];
  byId("polymer").value = String(POLYMERS.indexOf(one));
  byId("drawing").innerHTML = drawPolymer(one, { labels: true });
  Object.assign(walk, { machine: one, state: 0, before: -1, setting: -1, count: 0, said: [] });
  byId("size").textContent = plural(one.leads.length, "state");
  byId("parts").innerHTML = partsOf(one);
  byId("slow").innerHTML = slowTable(one.slow);
  byId("slowsays").textContent = one.slow.knows ? `It still knows what came before: ${one.slow.leads.length} situations.` : one.slow.says.some((said) => said.length > 1) ? "Only the present setting counts, and some settings make it tick." : "Only the present setting counts. It’s a logic gate.";
  showWalk();
}

function play() {
  clearInterval(walk.playing);
  walk.playing = walk.playing ? null : setInterval(() => (hear(Math.floor(Math.random() * 4)), showWalk()), 600);
  byId("play").textContent = walk.playing ? "Stop" : "Toss coins";
}

function startExplorer() {
  const groups = new Map();
  for (const one of POLYMERS) groups.set(one.group, [...(groups.get(one.group) ?? []), one]);
  for (const [name, some] of groups) {
    const group = document.createElement("optgroup");
    group.label = name;
    for (const one of some) group.append(new Option(one.name, POLYMERS.indexOf(one)));
    byId("polymer").append(group);
  }
  byId("polymer").addEventListener("change", ({ target }) => pick(Number(target.value)));
  byId("before").addEventListener("click", () => pick(Number(byId("polymer").value) - 1));
  byId("after").addEventListener("click", () => pick(Number(byId("polymer").value) + 1));
  byId("moves").addEventListener("click", ({ target }) => {
    const button = target.closest("[data-send]");
    if (button) (hear(Number(button.dataset.send)), showWalk());
  });
  byId("play").addEventListener("click", play);
  byId("again").addEventListener("click", () => pick(Number(byId("polymer").value)));
  document.addEventListener("click", ({ target }) => {
    const button = target.closest("[data-show]");
    if (!button) return;
    pick(POLYMERS.findIndex(({ name }) => name === button.dataset.show));
    byId("explorer").scrollIntoView({ behavior: "smooth" });
  });
  pick(Math.max(0, POLYMERS.findIndex(({ name }) => name === START)));
  for (const setting of [1, 1, 1, 1, 1, 1, 1]) hear(setting);
  showWalk();
}
