/* Pasts against futures: the entry is what is said at the end. How many numbers a linear version needs is the number of
   rows that aren't a mix of the others. */
function drawTable({ rows, columns, entries, wide = 320 }) {
  const [left, top] = [92, 74];
  const cell = Math.min(34, (wide - left - 4) / columns.length);
  const [width, height] = [left + cell * columns.length + 4, top + cell * rows.length + 4];
  const across = columns.map((name, j) => `<text x="${left + cell * (j + 0.5)}" y="${top - 8}" transform="rotate(-45 ${left + cell * (j + 0.5)} ${top - 8})">${name}</text>`);
  const down = rows.map((name, i) => `<text x="${left - 8}" y="${top + cell * (i + 0.5) + 4}" text-anchor="end">${name}</text>`);
  const cells = entries.flatMap((row, i) => row.map((value, j) => `<rect x="${left + cell * j + 1.5}" y="${top + cell * i + 1.5}" width="${cell - 3}" height="${cell - 3}" rx="4" fill="${value ? "var(--pos)" : "none"}" stroke="var(--soft)"/>`));
  return `<svg viewBox="0 0 ${width} ${height}" style="max-width:${width * 1.15}px" role="img" aria-label="${rows.map((name, i) => `${name}: ${entries[i].join(" ")}`).join("; ")}">${across.join("")}${down.join("")}${cells.join("")}</svg>`;
}

/* The gate of switch(on, keeper(mixer(A, −B))) is open as long as A hasn't come more often than B. */
function countingTable(steps) {
  const times = [...Array(steps + 1).keys()];
  const say = (letter) => times.map((count) => (count ? `${letter} × ${count}` : "nothing"));
  return { rows: say("A"), columns: say("B"), entries: times.map((up) => times.map((down) => (up > down ? 0 : 1))) };
}

function startTables() {
  byId("clocktable").innerHTML = drawTable(CLOCK_TABLE);
  const show = () => {
    const steps = Number(byId("steps").value);
    byId("counttable").innerHTML = drawTable(countingTable(steps));
    byId("countsays").textContent = `Runs of ${2 * steps + 2} steps: ${steps + 1} different rows, so ${steps + 1} numbers.`;
  };
  byId("steps").addEventListener("input", show);
  show();
}
