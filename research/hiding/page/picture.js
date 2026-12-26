/* A matrix as a picture: pink excites, blue inhibits, and the stronger the wire, the stronger the color. */

/* The value of a color from the style sheet, for light or dark. A canvas can't read it by itself. */
function color(name) {
  const probe = byId("probe");
  probe.style.color = `var(${name})`;
  return getComputedStyle(probe).color;
}

/* Rows hear and columns send. A gap sets the signals from outside apart. `full` is the size of a wire at full color. */
function drawMatrix(canvas, wires, full) {
  const [rows, columns] = [wires.length, wires[0].length];
  const wide = canvas.clientWidth || 320;
  const sharp = Math.min(2, devicePixelRatio || 1);
  const cell = Math.min(wide / (columns + 0.6), 44);
  const line = cell > 5 ? 1 : 0;
  canvas.width = wide * sharp;
  canvas.height = Math.ceil(cell * rows) * sharp;
  canvas.style.height = `${Math.ceil(cell * rows)}px`;
  const pen = canvas.getContext("2d");
  pen.scale(sharp, sharp);
  const [empty, excites, inhibits] = ["--bg", "--pos", "--neg"].map(color);
  wires.forEach((row, place) => row.forEach((value, column) => {
    const box = [(column + (column < rows ? 0 : 0.6)) * cell, place * cell, cell - line, cell - line];
    pen.globalAlpha = 1;
    pen.fillStyle = empty;
    pen.fillRect(...box);
    pen.globalAlpha = Math.min(1, Math.abs(value) / full);
    pen.fillStyle = value > 0 ? excites : inhibits;
    pen.fillRect(...box);
  }));
}
