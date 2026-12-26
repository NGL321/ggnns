/* Rebuild a signal from its largest pieces, with three dictionaries. */
const LONG = 256;
const rebuild = { signal: "photo line", dictionary: "wavelets", pieces: 12 };

function waves() {
  const rows = [[...Array(LONG)].map(() => 1)];
  for (let rhythm = 1; rhythm <= LONG / 2; rhythm++) {
    rows.push([...Array(LONG)].map((_, t) => Math.cos((2 * Math.PI * rhythm * t) / LONG)));
    if (rhythm < LONG / 2) rows.push([...Array(LONG)].map((_, t) => Math.sin((2 * Math.PI * rhythm * t) / LONG)));
  }
  return rows.map(unit);
}

const unit = (row) => {
  const size = Math.hypot(...row);
  return row.map((value) => value / size);
};

/* Random directions, each made square to all earlier ones. */
function randomPieces() {
  let seed = 7;
  const toss = () => ((seed = (seed * 48271) % 2147483647) / 2147483647) * 2 - 1;
  const rows = [];
  for (let i = 0; i < LONG; i++) {
    let row = [...Array(LONG)].map(() => toss() + toss() + toss());
    for (const other of rows) {
      const shared = row.reduce((sum, value, t) => sum + value * other[t], 0);
      row = row.map((value, t) => value - shared * other[t]);
    }
    rows.push(unit(row));
  }
  return rows;
}

const makers = { wavelets: () => haarBasis(LONG), waves, random: randomPieces };
const known = {};
const dictionary = (name) => (known[name] ??= makers[name]());

function showPieces() {
  const signal = SIGNALS[rebuild.signal];
  const average = signal.reduce((sum, value) => sum + value, 0) / LONG;
  const centered = signal.map((value) => value - average);
  const rows = dictionary(rebuild.dictionary);
  const amounts = rows.map((row, i) => [row.reduce((sum, value, t) => sum + value * centered[t], 0), i]).sort((one, other) => Math.abs(other[0]) - Math.abs(one[0]));
  const result = Array(LONG).fill(average);
  let kept = 0;
  const all = centered.reduce((sum, value) => sum + value * value, 0);
  for (const [amount, i] of amounts.slice(0, rebuild.pieces)) {
    kept += amount * amount;
    rows[i].forEach((value, t) => (result[t] += amount * value));
  }
  let enough = 0;
  for (let sum = 0; sum < 0.95 * all; enough++) sum += amounts[enough][0] ** 2;
  byId("rebuilt").innerHTML = drawLines([[signal, "var(--mute)", 1.5], [result, "var(--pos)", 2.4]], { name: `${rebuild.signal}, rebuilt from ${rebuild.pieces} pieces` });
  byId("piecessays").textContent = `${plural(rebuild.pieces, "piece")} of 256 ${rebuild.pieces === 1 ? "carries" : "carry"} ${Math.round((100 * kept) / all)}% of this signal. 95% ${enough === 1 ? "takes" : "take"} ${enough}.`;
  byId("howmany").value = rebuild.pieces;
  pressOne(document.querySelectorAll("[data-signal]"), (button) => button.dataset.signal === rebuild.signal);
  pressOne(document.querySelectorAll("[data-pieces]"), (button) => button.dataset.pieces === rebuild.dictionary);
}

function startPieces() {
  for (const button of document.querySelectorAll("[data-signal]")) button.addEventListener("click", () => ((rebuild.signal = button.dataset.signal), showPieces()));
  for (const button of document.querySelectorAll("[data-pieces]")) button.addEventListener("click", () => ((rebuild.dictionary = button.dataset.pieces), showPieces()));
  byId("howmany").addEventListener("input", ({ target }) => ((rebuild.pieces = Number(target.value)), showPieces()));
  showPieces();
}
