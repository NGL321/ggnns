/* Hide one yourself: choose a way, a polymer and how much, and see whether the search finds it. */
const now = { way: "clutter", polymer: 0, seed: 1, amount: Object.fromEntries(Object.entries(WAYS).map(([way, { start }]) => [way, start])) };

const kindOf = (polymer) => (polymer.onOff ? "on/off" : "straight");
const choices = () => PARTS.filter((polymer) => WAYS[now.way].kinds.includes(kindOf(polymer)));
const chosen = () => choices()[now.polymer] ?? choices()[0];
const wiresIn = (wires) => wires.flat().filter(Boolean).length;

function fillPolymers() {
  byId("polymer").replaceChildren(...choices().map((polymer, place) => new Option(`${polymer.name}: ${polymer.does}`, place)));
  byId("polymer").value = String(Math.min(now.polymer, choices().length - 1));
  now.polymer = Number(byId("polymer").value);
}

function showWay() {
  const way = WAYS[now.way];
  pressOne(document.querySelectorAll("[data-way]"), (button) => button.dataset.way === now.way);
  fillPolymers();
  Object.assign(byId("amount"), { min: way.from, max: way.to, step: way.each, value: now.amount[now.way] });
  byId("ask").textContent = way.ask;
  byId("about").innerHTML = ABOUT[now.way];
  hideIt();
}

function hideIt() {
  const [way, polymer, amount] = [WAYS[now.way], chosen(), now.amount[now.way]];
  const part = { wires: polymer.matrix, onOff: polymer.onOff };
  const everyone = PARTS.filter((one) => one.onOff && one.shares).map((one) => ({ wires: one.matrix, onOff: true }));
  const others = everyone.filter((one) => one.wires !== polymer.matrix);
  const hidden = way.hide(part, amount, randomFrom(now.seed), others);
  byId("howmuch").textContent = way.unit(amount);
  byId("amount").setAttribute("aria-valuetext", way.unit(amount));
  showLarge(hidden, way);
  showFound(hidden, polymer, amount);
}

function answer(id, yes, words) {
  byId(id).classList.toggle("yes", yes);
  byId(id).innerHTML = `<b>${yes ? "Yes" : "No"}</b><span>${words}</span>`;
}

function showLarge({ picture, large, alone }, way) {
  const works = same(alone, large);
  drawMatrix(byId("large"), picture, way.size);
  byId("largesize").textContent = `${plural(picture.length, "neuron")}, ${plural(wiresIn(picture), "weight")}`;
  byId("says").innerHTML = drawTrace(large, { faint: alone, name: "The large network" });
  answer("works", works, `The large network ${works ? "still" : "no longer"} does the job.`);
}

function showFound({ found, back, wires, large, small }, polymer, amount) {
  const something = Boolean(found) && wiresIn(found) > 0;
  const right = something && sameWiring(polymer.matrix, found, !polymer.onOff);
  const proven = something && same(large, small);
  byId("small").hidden = !something;
  if (something) drawMatrix(byId("small"), found, 1);
  byId("smallsize").textContent = something ? `${plural(found.length, "neuron")}, ${plural(wiresIn(found), "wire")}` : "Nothing";
  byId("drawing").innerHTML = right ? drawPolymer(polymer, { labels: true }) : "";
  byId("back").textContent = back === undefined || amount === 1 ? "" : `Of all ${amount} parts, ${back} came back, with ${plural(wires, "wire")} in all.`;
  const simpler = proven && wiresIn(found) < wiresIn(polymer.matrix);
  answer("found", right, `The search ${right ? "finds the part, with all its wires." : something ? `comes back with ${simpler ? "simpler" : "other"} wires.` : "comes back with nothing."}`);
  answer("proven", proven, `The small network ${proven ? "says the same as the large one." : "doesn’t say what the large one says."}`);
}

function startHiding() {
  for (const button of document.querySelectorAll("[data-way]"))
    button.addEventListener("click", () => {
      now.way = button.dataset.way;
      now.polymer = WAYS[now.way].first ?? 0;
      showWay();
    });
  byId("polymer").addEventListener("change", (event) => {
    now.polymer = Number(event.target.value);
    hideIt();
  });
  byId("amount").addEventListener("input", (event) => {
    now.amount[now.way] = Number(event.target.value);
    hideIt();
  });
  byId("again").addEventListener("click", () => {
    now.seed += 1;
    hideIt();
  });
  addEventListener("resize", hideIt);
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", hideIt);
  showWay();
}
