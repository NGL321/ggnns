/* Eigenvalues as points. With degrees counted once, the circle around 1 separates what fades from what grows. */
function drawPlane(values, chosen, once, reach = {}) {
  const spread = [...values, 0, 1].map(pair);
  const right = Math.max(reach.right ?? 0, once ? 2.15 : 2.5, ...spread.map(([x]) => x + 0.3));
  const left = Math.min(reach.left ?? 0, once ? -0.25 : -0.6, ...spread.map(([x]) => x - 0.3));
  const high = Math.max(reach.high ?? 0, 1.2, ...spread.map(([, y]) => Math.abs(y) + 0.25));
  const [unit, wide] = [200 / (right - left), 200];
  const tall = 2 * high * unit;
  const place = ([x, y]) => [(x - left) * unit, (high - y) * unit];
  const [zero, one] = [place([0, 0]), place([1, 0])];
  const ground = once
    ? `<circle cx="${one[0]}" cy="${one[1]}" r="${unit}" fill="var(--soft)" stroke="var(--mute)" stroke-width="1"/>
       <text x="${one[0]}" y="${one[1] + unit * 0.55}" text-anchor="middle">fades</text><text x="${wide - 2}" y="${tall - 4}" text-anchor="end">grows</text>`
    : `<rect x="${zero[0]}" y="0" width="${wide - zero[0]}" height="${tall}" fill="var(--soft)"/><text x="${wide - 4}" y="${tall - 5}" text-anchor="end">fades</text>`;
  const axes = `<path d="M0 ${zero[1]}H${wide}" stroke="var(--mute)" stroke-width=".8"/><path d="M${one[0]} ${one[1] - 3}v6M${zero[0]} ${zero[1] - 3}v6" stroke="var(--mute)"/>
    <text x="${one[0] + 3}" y="${one[1] + 13}">1</text><text x="${zero[0] - 3}" y="${zero[1] + 13}" text-anchor="end">0</text>`;
  const spots = new Map();
  values.forEach((value, index) => spots.set(say(value), [...(spots.get(say(value)) ?? []), index]));
  const dots = [...spots.values()].map((all) => {
    const [x, y] = place(pair(values[all[0]]));
    const on = all.includes(chosen);
    return `<g ${chosen === null ? "" : `role="button" tabindex="0" data-first="${all[0]}" aria-label="Eigenvalue ${say(values[all[0]])}"`}>
      <circle cx="${x}" cy="${y}" r="14" fill="transparent"/><circle cx="${x}" cy="${y}" r="${on ? 7 : 5.5}" fill="${on ? "var(--pick)" : "var(--ink)"}" stroke="var(--pane)" stroke-width="1.5"/>
      ${all.length > 1 ? `<text x="${x + 8}" y="${y - 7}">×${all.length}</text>` : ""}</g>`;
  });
  return `<svg viewBox="0 0 ${wide} ${tall.toFixed(1)}">${ground}${axes}${dots.join("")}</svg>`;
}
