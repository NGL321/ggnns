const TEX = { trust: true, strict: false, throwOnError: false };
const toTex = (one) => {
  const text = say(one).replaceAll("−", "-").replaceAll(" ", "");
  const real = pair(one)[0];
  return Math.abs(pair(one)[1]) > 1e-9 || !real ? text : `\\htmlClass{${real < 0 ? "neg" : "pos"}}{${text}}`;
};
const column = (vector) => `\\begin{bmatrix}${vector.map(toTex).join("\\\\")}\\end{bmatrix}`;
const grid = (rows) => `\\begin{bmatrix}${rows.map((row) => row.join("&")).join("\\\\")}\\end{bmatrix}`;
const labels = (words) => `\\begin{array}{r}${words.map((word) => `\\text{\\footnotesize ${word}}`).join("\\\\")}\\end{array}`;

/* The degrees on the diagonal, minus the wires. */
function laplacianOf({ wires, signals }, count) {
  const add = (list) => list.reduce((sum, value) => sum + Math.abs(value), 0);
  return wires.map((row, place) => {
    const degree = count === "once" ? Number(place >= signals) : count === "in" ? add(row) : add(wires.map((other) => other[place]));
    return row.map((value, source) => (source === place ? degree : 0) - value + 0);
  });
}

function equation(polymer, count, one, level) {
  const vector = one.vectors[level];
  const mark = level ? `_{${level + 1}}` : one.vectors.length > 1 ? "_{1}" : "";
  const left = `${labels(titles(polymer))}\\;\\underbrace{${grid(laplacianOf(polymer, count))}}_{\\mathbf{L}\\,=\\,\\mathbf{D}-\\mathbf{W}}\\underbrace{${column(vector)}}_{\\mathbf{v}${mark}}`;
  const value = say(one.value).replaceAll("−", "-");
  const right = `\\underbrace{\\htmlClass{pick}{${value.includes(" ") ? `(${value})` : value}}}_{\\mu}\\,\\mathbf{v}${mark}`;
  return `${left}\\;=\\;${right}${level ? `\\;-\\;\\mathbf{v}_{${level}}` : ""}`;
}

/* Make an equation a little smaller if it is wider than its box. */
function fit(element) {
  const whole = element.querySelector(".katex");
  if (!whole) return;
  element.style.fontSize = "";
  const { paddingLeft, paddingRight } = getComputedStyle(element);
  const room = element.clientWidth - parseFloat(paddingLeft) - parseFloat(paddingRight) - 2;
  element.style.fontSize = `${Math.min(1, Math.max(0.7, room / whole.getBoundingClientRect().width))}em`;
}

function setTex(element, tex) {
  if (!window.katex) return;
  katex.render(tex, element, TEX);
  fit(element);
}

const fitAll = () => document.querySelectorAll(".scroll").forEach(fit);
document.fonts?.ready.then(fitAll);
addEventListener("resize", fitAll);
for (const element of document.querySelectorAll("[data-tex]")) setTex(element, element.dataset.tex);
