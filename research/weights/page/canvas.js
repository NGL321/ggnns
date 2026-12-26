/* What the charts on a canvas share. */

/* A canvas that fills its box, with sharp pixels. Gives its context, width and height. */
function prepareCanvas(canvas, tall) {
  const wide = canvas.clientWidth || 600;
  const sharp = Math.min(2, devicePixelRatio || 1);
  canvas.width = wide * sharp;
  canvas.height = tall * sharp;
  canvas.style.height = `${tall}px`;
  const pen = canvas.getContext("2d");
  pen.scale(sharp, sharp);
  pen.font = "500 12px Inter, system-ui, sans-serif";
  return [pen, wide, tall];
}

/* The value of a color from the style sheet, for light or dark. A canvas can't read it by itself. */
function color(name) {
  const probe = byId("probe");
  probe.style.color = `var(${name})`;
  return getComputedStyle(probe).color;
}

/* Remembers what a function gave for the same key, because sliders ask again and again. */
function remembering(compute) {
  const known = new Map();
  return (key, ...rest) => {
    if (!known.has(key)) known.set(key, compute(...rest));
    return known.get(key);
  };
}
