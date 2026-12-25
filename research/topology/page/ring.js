/* A hole as a ring: one bead for every step around it. A twist turns over whatever passes it. */
const RING = 58;

function beadAt(place, steps) {
  const turn = (2 * Math.PI * place) / steps - Math.PI / 2;
  return [90 + RING * Math.cos(turn), 82 + RING * Math.sin(turn)];
}

function drawTwist([x, y], degrees = 0) {
  return `<g transform="translate(${x},${y}) rotate(${degrees})"><rect x="-11" y="-9" width="22" height="18" fill="var(--pane)"/><path d="M-11 -5C-3 -5 3 5 11 5M-11 5C-3 5 3 -5 11 -5" fill="none" stroke="var(--ink)" stroke-width="2.4"/></g>`;
}

function drawRing(steps, sign, held) {
  const beads = held.map((value, place) => {
    const [x, y] = beadAt(place, steps);
    return `<circle cx="${x}" cy="${y}" r="16" fill="var(--pane)" stroke="var(--mute)" stroke-width="2"/>
      <circle cx="${x}" cy="${y}" r="${value ? 13 : 0}" fill="${value < 0 ? "var(--neg)" : "var(--pos)"}"/>`;
  });
  const twist = sign > 0 ? "" : drawTwist(beadAt(steps - 0.5, steps), (360 * (steps - 0.5)) / steps);
  return `<svg viewBox="0 0 180 164" role="img" aria-label="A ring of ${plural(steps, "step")}, ${sign > 0 ? "plain" : "with a twist"}">
    <circle cx="90" cy="82" r="${RING}" fill="none" stroke="var(--soft)" stroke-width="10"/>${twist}${beads.join("")}</svg>`;
}
