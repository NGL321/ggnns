/* The resting states of the chooser over all pairs of held signals. Drawn with a control of 2, so that the sheets can be told apart. */
const PUSH = 2;
const spot = (a, b, height) => [132 + a * 70 - b * 52, 116 + a * 16 + b * 38 - height * 46];

const SHEETS = [
  { color: "var(--neg)", holds: true, height: () => 0, corners: [[0, 0], [2, 1], [2, 2], [0, 2]] },
  { color: "var(--mute)", holds: false, height: (a, b) => (PUSH * b - a) / (PUSH * PUSH - 1), corners: [[0, 0], [2, 1], [2, 2], [1, 2]] },
  { color: "var(--pos)", holds: true, height: (a) => a, corners: [[0, 0], [2, 0], [2, 2], [1, 2]] },
];

/* The closed sheet reaches as far as B is strong enough, the open one as far as A is, and the middle one joins them. */
function restingStates(a, b) {
  const fits = [a <= PUSH * b, a <= PUSH * b && b <= PUSH * a, b <= PUSH * a];
  return SHEETS.filter((_, number) => fits[number]).map((sheet) => ({ sheet, height: sheet.height(a, b) }));
}

function showSurface() {
  const [a, b] = [Number(byId("heldA").value), Number(byId("heldB").value)];
  const states = restingStates(a, b);
  const outline = (corners, height) => `M${corners.map(([x, y]) => spot(x, y, height(x, y))).join("L")}Z`;
  const sheets = SHEETS.map((sheet) => `<path d="${outline(sheet.corners, sheet.height)}" fill="${sheet.color}" fill-opacity=".34" stroke="${sheet.color}" stroke-width="1.6"/>`);
  const floor = `<path d="${outline([[0, 0], [2, 0], [2, 2], [0, 2]], () => -0.9)}" fill="none" stroke="var(--mute)" stroke-dasharray="3 4"/>`;
  const [foot, top] = [spot(a, b, -0.9), spot(a, b, 2)];
  const dots = states.map(({ sheet, height }) => {
    const [x, y] = spot(a, b, height);
    return `<circle cx="${x}" cy="${y}" r="6" fill="${sheet.holds ? sheet.color : "var(--pane)"}" stroke="var(--ink)" stroke-width="2"/>`;
  });
  const [right, left] = [spot(1.5, 0, -0.9), spot(0, 1.2, -0.9)];
  byId("surface").innerHTML = `<svg viewBox="0 0 300 276" role="img" aria-label="${plural(states.length, "resting state")} with A at ${a} and B at ${b}">${floor}${sheets.join("")}
    <path d="M${foot}L${top}" stroke="var(--ink)" stroke-width="1.5"/><circle cx="${foot[0]}" cy="${foot[1]}" r="3.5" fill="var(--ink)"/>${dots.join("")}
    <text x="${right[0] + 4}" y="${right[1] - 8}" text-anchor="middle">more A</text><text x="${left[0] - 8}" y="${left[1] + 12}" text-anchor="end">more B</text></svg>`;
  byId("restsays").textContent = states.length === 1 ? "One resting state. The stronger signal wins, no matter which came first." : "Three resting states: open, closed, and one in between that can’t hold. Whichever signal came first decides.";
}

function startSurface() {
  for (const id of ["heldA", "heldB"]) byId(id).addEventListener("input", showSurface);
  showSurface();
}
