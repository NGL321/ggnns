/* One meaning, many pictures: a polymer, its formula, and others that do the same. */
const GROUPS = [
  ["One monomer", (one) => one.kinds.length === 1],
  ["Two monomers, no switch", (one) => one.kinds.length === 2 && !one.kinds.includes("switch")],
  ["Two monomers with a switch", (one) => one.kinds.length === 2 && one.kinds.includes("switch")],
  ["Three monomers", (one) => one.kinds.length === 3],
];

function typeset(box, lines) {
  box.innerHTML = lines.map(() => '<div class="scroll formula"></div>').join("");
  lines.forEach((line, i) => window.katex && katex.render(line, box.children[i], { displayMode: true, throwOnError: false, trust: true, strict: false }));
}

const pictureCard = (polymer) => `<div class="card">${drawPolymer(polymer)}<code>${polymer.name}</code></div>`;

function showClass(place) {
  const one = CLASSES[place];
  byId("meaning").value = place;
  byId("drawing").innerHTML = drawPolymer(one, { labels: true });
  typeset(byId("formulas"), one.formulas);
  const more = one.count - 1 - one.others.length;
  byId("howmany").innerHTML = one.count > 1 ? `<b>${plural(one.count - 1, "other polymer does", "other polymers do")} exactly the same.</b>${more > 0 ? ` ${one.others.length === 1 ? "One" : `${one.others.length}`} of them:` : ""}` : "<b>No other polymer with up to three monomers does the same.</b>";
  byId("others").innerHTML = one.others.map(pictureCard).join("");
}

function startExplorer() {
  const list = byId("meaning");
  list.innerHTML = GROUPS.map(([title, belongs]) => {
    const options = CLASSES.map((one, place) => (belongs(one) ? `<option value="${place}">${one.name}</option>` : "")).join("");
    return options && `<optgroup label="${title}">${options}</optgroup>`;
  }).join("");
  list.addEventListener("change", () => showClass(Number(list.value)));
  byId("before").addEventListener("click", () => showClass((Number(list.value) + CLASSES.length - 1) % CLASSES.length));
  byId("after").addEventListener("click", () => showClass((Number(list.value) + 1) % CLASSES.length));
  showClass(Math.max(0, CLASSES.findIndex((one) => one.name === "keeper(A)")));
}
