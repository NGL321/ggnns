// Ties the page together: which network, what is unfolded, what is selected.

const NETWORKS = JSON.parse(document.getElementById("networks").textContent);

const canvas = document.getElementById("drawing");
const picker = document.getElementById("picker");
const levelButtons = [...document.querySelectorAll("[data-level]")];
const viewButtons = [...document.querySelectorAll("[data-view]")];
const steps = document.getElementById("steps");
const painter = new Painter(canvas);
const views = { graph: new GraphView(painter), matrix: new MatrixView(painter) };
const panel = new Panel(document.getElementById("panel"), { toggle, select });

const HELP = "The panel has the same network as text. Arrow keys move, plus and minus zoom, zero goes back.";

let network;
let scene;
let flowsDown;
let viewName = "graph";

const view = () => views[viewName];

// ---------------------------------------------------------------- what is shown

function openNetwork(index) {
  network = new Network(NETWORKS[index]);
  views.matrix.steps = steps.value = "all";
  setLevel("blocks");
  setView(viewName);
}

/** Blocks: every group folded. Layers: every group open. Neurons: every layer unrolled too. */
function setLevel(level) {
  for (const group of network.groups) group.open = level !== "blocks";
  for (const layer of network.layers) layer.open = level === "neurons";
  arrange();
  goHome();
}

/** Show the graph or the matrix. What is folded and what is selected stays the same. */
function setView(name) {
  viewName = name;
  for (const button of viewButtons) button.setAttribute("aria-pressed", button.dataset.view === name);
  const isMatrix = name === "matrix";
  document.getElementById("rotate").hidden = isMatrix;
  steps.hidden = !isMatrix || new Set(network.links.map((link) => link.next)).size < 2;
  canvas.setAttribute("aria-label", `The network as ${isMatrix ? "its adjacency matrix" : "a graph"}. ${HELP}`);
  if (scene) {
    scene.view = name;
    panel.show(scene);
    goHome();
  }
}

/** Which level everything is at, or undefined if it's a mix. */
function currentLevel() {
  const allGroups = (open) => network.groups.every((group) => group.open === open);
  const allLayers = (open) => network.layers.every((layer) => layer.open === open);
  if (allLayers(true) && allGroups(true)) return "neurons";
  if (!allLayers(false)) return undefined;
  if (allGroups(false)) return "blocks";
  return allGroups(true) ? "layers" : undefined;
}

/** Lay everything out again, after something was folded or unfolded. */
function arrange(selection = null) {
  const edges = visibleEdges(network);
  const layout = layOut(network, edges, flowsDown);
  scene = { network, layout, edges, view: viewName };
  for (const one of Object.values(views)) one.arrange(scene);
  select(selection);
  const level = currentLevel();
  for (const button of levelButtons) button.setAttribute("aria-pressed", button.dataset.level === level);
}

function select(selection) {
  scene.selection = selection;
  scene.around =
    selection?.position === undefined ? null : wiresAround(network, selection.position, scene.edges, scene.layout);
  panel.show(scene);
  redraw();
}

/** Fold or unfold one node, and keep it where it is on the screen. */
function toggle(node) {
  const { camera } = view();
  const before = view().rectOf(node);
  const [screenX, screenY] = [before.x * camera.scale + camera.x, before.y * camera.scale + camera.y];
  node.open = !node.open;
  arrange({ node });
  const after = view().rectOf(node);
  camera.set({ scale: camera.scale, x: screenX - after.x * camera.scale, y: screenY - after.y * camera.scale });
  bringIntoView(after);
}

/** Glide so that a rectangle fits on the screen, if it doesn't already. */
function bringIntoView(rect) {
  const { camera, area } = view();
  const [left, top] = camera.toPage(area.left, area.top);
  const [right, bottom] = camera.toPage(area.left + area.width, area.top + area.height);
  const visible = rect.x >= left && rect.y >= top && rect.x + rect.width <= right && rect.y + rect.height <= bottom;
  if (visible) redraw();
  else camera.glideTo(view().viewOf(rect), redraw);
}

function goHome() {
  view().camera.set(view().home());
  redraw();
}

// ---------------------------------------------------------------- drawing

let waiting = false;

function redraw() {
  if (waiting) return;
  waiting = true;
  requestAnimationFrame(() => {
    waiting = false;
    view().draw(scene, redraw);
  });
}

// ---------------------------------------------------------------- pointing

function tap(screenX, screenY) {
  const hit = view().whatIsAt(screenX, screenY);
  if (!hit) return select(null);
  const { selection } = scene;
  const again = selection?.node === hit.node && selection?.position === undefined && hit.position === undefined;
  if (hit.edge) select(hit);
  else if (hit.fold) toggle(hit.node);
  else if (hit.position === undefined && again && !hit.node.open) toggle(hit.node);
  else select(hit);
}

const pointers = new Map();
let moved = 0;

const pointOf = (event) => {
  const { left, top } = canvas.getBoundingClientRect();
  return { x: event.clientX - left, y: event.clientY - top };
};

canvas.addEventListener("pointerdown", (event) => {
  canvas.setPointerCapture(event.pointerId);
  pointers.set(event.pointerId, pointOf(event));
  if (pointers.size === 1) moved = 0;
});

canvas.addEventListener("pointermove", (event) => {
  const now = pointOf(event);
  const before = pointers.get(event.pointerId);
  if (!before) {
    canvas.style.cursor = view().whatIsAt(now.x, now.y) ? "pointer" : "grab";
    return;
  }
  const others = [...pointers].filter(([id]) => id !== event.pointerId).map(([, point]) => point);
  if (others.length) {
    const [other] = others;
    const spread = (point) => Math.hypot(point.x - other.x, point.y - other.y);
    view().camera.zoomAt((now.x + other.x) / 2, (now.y + other.y) / 2, spread(now) / (spread(before) || 1));
    view().camera.pan((now.x - before.x) / 2, (now.y - before.y) / 2);
  } else {
    view().camera.pan(now.x - before.x, now.y - before.y);
  }
  moved += Math.hypot(now.x - before.x, now.y - before.y);
  pointers.set(event.pointerId, now);
  if (moved > 5) redraw();
});

canvas.addEventListener("pointerup", (event) => {
  const { x, y } = pointOf(event);
  if (pointers.size === 1 && moved <= 5) tap(x, y);
  pointers.delete(event.pointerId);
});
canvas.addEventListener("pointercancel", (event) => pointers.delete(event.pointerId));

canvas.addEventListener(
  "wheel",
  (event) => {
    event.preventDefault();
    const { x, y } = pointOf(event);
    const amount = event.deltaMode ? event.deltaY * 16 : event.deltaY;
    view().camera.zoomAt(x, y, Math.exp(-amount * (event.ctrlKey ? 0.01 : 0.0016)));
    redraw();
  },
  { passive: false },
);

// ---------------------------------------------------------------- keys and buttons

const middle = () => [painter.screen.width / 2, painter.screen.height / 2];

const KEYS = {
  ArrowLeft: () => view().camera.pan(60, 0),
  ArrowRight: () => view().camera.pan(-60, 0),
  ArrowUp: () => view().camera.pan(0, 60),
  ArrowDown: () => view().camera.pan(0, -60),
  "+": () => view().camera.zoomAt(...middle(), 1.25),
  "=": () => view().camera.zoomAt(...middle(), 1.25),
  "-": () => view().camera.zoomAt(...middle(), 0.8),
  0: () => goHome(),
  Escape: () => select(null),
};

canvas.addEventListener("keydown", (event) => {
  if (!KEYS[event.key]) return;
  event.preventDefault();
  KEYS[event.key]();
  redraw();
});

for (const button of levelButtons) button.addEventListener("click", () => setLevel(button.dataset.level));
document.getElementById("fit").addEventListener("click", () => {
  view().camera.glideTo(view().viewOf(view().all()), redraw);
});
document.getElementById("rotate").addEventListener("click", () => {
  flowsDown = !flowsDown;
  arrange();
  goHome();
});
for (const button of viewButtons) button.addEventListener("click", () => setView(button.dataset.view));
steps.addEventListener("change", () => {
  views.matrix.steps = steps.value;
  redraw();
});
picker.addEventListener("change", () => openNetwork(picker.selectedIndex));

// ---------------------------------------------------------------- starting

new ResizeObserver(() => {
  painter.resize();
  if (scene) redraw();
}).observe(canvas);

const newColors = () => {
  painter.readColors();
  if (scene) redraw();
};
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", newColors);
new MutationObserver(newColors).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

async function start() {
  for (const { name } of NETWORKS) picker.append(new Option(name));
  picker.hidden = NETWORKS.length === 1;
  document.getElementById("only").textContent = NETWORKS.length === 1 ? NETWORKS[0].name : "";
  await Promise.race([
    Promise.all(Object.values(FONTS).map((font) => document.fonts.load(font))),
    new Promise((resolve) => setTimeout(resolve, 1200)),
  ]).catch(() => {});
  painter.resize();
  flowsDown = painter.screen.height > painter.screen.width * 0.9;
  openNetwork(0);
}

start();
