/* Join two parts, and see which properties are left. */
const joining = { way: 2, first: 2, second: 5 };
const HOW = ["What the first one says goes to A of the second.", "A mixer hears both of them.", "What it says goes back to its own B."];

function showJoin(changed = {}) {
  Object.assign(joining, changed);
  const { parts, whole, properties } = JOINED;
  const loop = joining.way === 2;
  if (loop && !parts[joining.first].loops) joining.first = parts.findIndex((part) => part.loops);
  const [first, second] = [parts[joining.first], parts[joining.second]];
  pressOne(document.querySelectorAll("[data-way]"), (button) => Number(button.dataset.way) === joining.way);
  byId("first").innerHTML = parts.map((part, place) => (loop && !part.loops ? "" : `<option value="${place}">${part.name}</option>`)).join("");
  byId("first").value = joining.first;
  byId("second").value = joining.second;
  byId("secondpicker").hidden = byId("secondpart").hidden = loop;
  byId("firstpart").innerHTML = drawPolymer(first);
  byId("secondpart").innerHTML = drawPolymer(second);
  byId("how").textContent = HOW[joining.way];
  const has = whole[joining.way][joining.first][loop ? joining.first : joining.second];
  const sign = (bit) => (bit === "1" ? '<i class="yes" aria-label="yes">✓</i>' : '<i class="no" aria-label="no">–</i>');
  byId("bits").innerHTML = `<thead><tr><th></th><th>${loop ? "Part" : "First"}</th>${loop ? "" : "<th>Second</th>"}<th>Whole</th></tr></thead><tbody>${properties.map(({ name }, k) => {
    const mine = loop ? [first.has[k]] : [first.has[k], second.has[k]];
    const lost = mine.every((bit) => bit === "1") && has[k] === "0";
    return `<tr${lost ? ' class="lost"' : ""}><th>${name}</th>${mine.map((bit) => `<td>${sign(bit)}</td>`).join("")}<td>${lost ? "<b>lost</b>" : sign(has[k])}</td></tr>`;
  }).join("")}</tbody>`;
}

function startJoin() {
  byId("second").innerHTML = JOINED.parts.map((part, place) => `<option value="${place}">${part.name}</option>`).join("");
  for (const button of document.querySelectorAll("[data-way]")) button.addEventListener("click", () => showJoin({ way: Number(button.dataset.way) }));
  for (const name of ["first", "second"]) byId(name).addEventListener("change", (event) => showJoin({ [name]: Number(event.target.value) }));
  showJoin();
}
