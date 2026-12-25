/* Two loops that share a neuron, or that sit one behind the other. */
const loops = { first: "1,1", second: "2,-1", linked: true };
const bothLoops = () => [loops.first, loops.second].map((text) => text.split(",").map(Number));

function runLoops(steps = 26) {
  const [[d1, s1], [d2, s2]] = bothLoops();
  const [one, two] = [[], []];
  const at = (list, step) => list[step] ?? 0;
  for (let step = 0; step < steps; step++) {
    const input = step === 1 ? 1 : 0;
    if (loops.linked) one.push(input + s1 * at(one, step - d1) + s2 * at(one, step - d2));
    else {
      one.push(input + s1 * at(one, step - d1));
      two.push(at(one, step - 1) + s2 * at(two, step - d2));
    }
  }
  return loops.linked ? one : two;
}

function sayPair() {
  const [[d1, s1], [d2, s2]] = bothLoops();
  if (!loops.linked) {
    const late = Math.max(...runLoops().slice(-8).map(Math.abs));
    return late > 1 ? "Apart: it grows by the same amount every round. It piles up, but it never runs away." : "Apart: each one does its own thing, and nothing runs away.";
  }
  if (d1 === d2 && s1 !== s2) return "Linked: what comes back through one loop is cancelled by the other, so nothing stays.";
  const [[short, plain], [long, sign]] = d1 < d2 ? [[d1, s1], [d2, s2]] : [[d2, s2], [d1, s1]];
  if (long === 2 * short && sign < 0) return `Linked, but it doesn’t run away. One loop is twice as long as the other and has a twist. Together they make a new rhythm of ${(plain > 0 ? 6 : 3) * short} steps, which neither of them has.`;
  return "Linked: every round feeds both loops, so it runs away.";
}

function drawLoops() {
  const [[d1, s1], [d2, s2]] = bothLoops();
  const ring = (x, steps, sign) => `<circle cx="${x}" cy="60" r="36" fill="none" stroke="var(--soft)" stroke-width="9"/>${sign > 0 ? "" : drawTwist([x, 24])}<text x="${x}" y="58" text-anchor="middle">${steps}</text><text x="${x}" y="72" text-anchor="middle" style="font-weight:500">${steps > 1 ? "steps" : "step"}</text>`;
  const dot = (x) => `<circle cx="${x}" cy="60" r="11" fill="var(--mixer)"/>`;
  const inside = loops.linked
    ? ring(94, d1, s1) + ring(166, d2, s2) + dot(130)
    : `${ring(64, d1, s1)}${ring(196, d2, s2)}<path d="M112 60H142" stroke="var(--pos)" stroke-width="2.4"/><path d="M149 60l-9 -5v10z" fill="var(--pos)"/>${dot(100)}${dot(160)}`;
  return `<svg viewBox="0 0 260 118" role="img" aria-label="Two loops, ${loops.linked ? "sharing a neuron" : "one behind the other"}">${inside}</svg>`;
}

function showPairs() {
  byId("pairdrawing").innerHTML = drawLoops();
  byId("pairtrace").innerHTML = drawTrace(runLoops(), { marks: hears("tap", 26) });
  byId("pairsays").textContent = sayPair();
  pressOne(document.querySelectorAll("#pairs [data-linked]"), ({ dataset }) => String(loops.linked) === dataset.linked);
}

function startPairs() {
  const kinds = [1, 2, 3, 4].flatMap((delay) => [1, -1].map((sign) => [delay, sign])).filter(([delay, sign]) => delay > 1 || sign > 0);
  for (const id of ["first", "second"]) {
    for (const [delay, sign] of kinds) byId(id).add(new Option(`${plural(delay, "step")}, ${sign > 0 ? "plain" : "twisted"}`, `${delay},${sign}`));
    byId(id).value = loops[id];
    byId(id).addEventListener("change", () => ((loops[id] = byId(id).value), showPairs()));
  }
  for (const button of document.querySelectorAll("#pairs [data-linked]"))
    button.addEventListener("click", () => ((loops.linked = button.dataset.linked === "true"), showPairs()));
  const say = (delay, sign) => `${delay} ${sign > 0 ? "plain" : "twisted"}`;
  const ends = (growth) => (growth === 0 ? "<b>cancels</b>" : growth === 1 ? "<b>new rhythm</b>" : `×${growth.toFixed(2)} a step`);
  byId("pairtable").innerHTML = PAIRS.map(([d1, s1, d2, s2, count, growth]) => `<tr><td>${say(d1, s1)}</td><td>${say(d2, s2)}</td><td>${ends(growth)}</td><td>${count}</td></tr>`).join("");
  showPairs();
}
