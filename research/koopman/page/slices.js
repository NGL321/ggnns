/* The four matrices as slices of one block of numbers. Pink adds, blue subtracts, and an empty cell is 0. */
function drawSlice(matrix, active, name) {
  const size = matrix.length;
  const cell = 30;
  const cells = matrix.flatMap((row, i) => row.map((weight, j) => {
    const tone = weight > 0 ? "var(--pos)" : weight < 0 ? "var(--neg)" : "none";
    const text = weight && size <= 7 ? `<text x="${j * cell + cell / 2}" y="${i * cell + cell / 2 + 5}" text-anchor="middle" style="fill:var(--bg);font-size:${size > 5 ? 13 : 15}px">${minus(Number.isInteger(weight) ? weight : weight.toFixed(1))}</text>` : "";
    return `<rect x="${j * cell + 1.5}" y="${i * cell + 1.5}" width="${cell - 3}" height="${cell - 3}" rx="4" fill="${tone}" stroke="var(--soft)"/>${text}`;
  }));
  return `<figure class="slice" data-active="${active}"><figcaption>${name}</figcaption><svg viewBox="0 0 ${size * cell} ${size * cell}" role="img" aria-label="Matrix for ${name}: ${matrix.map((row) => row.join(" ")).join("; ")}">${cells.join("")}</svg></figure>`;
}
