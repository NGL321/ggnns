/* Five copies of one polymer in five different states. All hear the same signal, and that puts them in any order. */
const game = { at: [...SHUFFLE.home], line: [], done: [], timer: null };
const COLORS = ["var(--pos)", "var(--neg)", "var(--keeper)", "var(--turner)", "var(--switch)"];
const HOME = new Set(SHUFFLE.home);

/* The shortest word that brings the copies from where they are to these states, or null. */
function wordTo(goal) {
  const key = (at) => at.join();
  const [from, end] = [key(game.at), key(goal)];
  const came = new Map([[from, null]]);
  let layer = [game.at];
  while (layer.length && !came.has(end)) {
    const next = [];
    for (const at of layer)
      for (const setting of [0, 1]) {
        const after = at.map((state) => SHUFFLE.leads[state][setting]);
        if (new Set(after).size < after.length || came.has(key(after))) continue;
        came.set(key(after), [key(at), setting]);
        next.push(after);
      }
    layer = next;
  }
  if (!came.has(end)) return null;
  const word = [];
  for (let at = end; came.get(at); at = came.get(at)[0]) word.unshift(came.get(at)[1]);
  return word;
}

function drawGame() {
  const [size, places] = [340, seats(SHUFFLE.leads.length, { size: 340, edge: 40 })];
  const rings = places.map(([x, y], state) => `<circle cx="${x}" cy="${y}" r="21" fill="${HOME.has(state) ? "var(--soft)" : "none"}" stroke="var(--soft)" stroke-width="2"/>`);
  const tokens = COLORS.map((color, copy) => `<g class="token" data-copy="${copy}"><circle r="16" fill="${color}"/><text y="5.5" text-anchor="middle">${copy + 1}</text></g>`);
  byId("game").innerHTML = `<svg viewBox="0 0 ${size} ${size}" role="img" aria-label="Fourteen states, and five copies in different ones">${rings.join("")}${tokens.join("")}</svg>`;
  moveTokens();
}

function moveTokens() {
  const places = seats(SHUFFLE.leads.length, { size: 340, edge: 40 });
  for (const token of byId("game").querySelectorAll(".token")) {
    const [x, y] = places[game.at[token.dataset.copy]];
    token.style.transform = `translate(${x}px, ${y}px)`;
  }
  const home = SHUFFLE.home.map((state) => game.at.indexOf(state) + 1);
  byId("order").textContent = home.every(Boolean) ? `Order: ${home.join(" ")}` : "On the way";
  byId("word").innerHTML = [...game.done.map((setting) => [setting, 1]), ...game.line.map((setting) => [setting, 0])].map(([setting, past]) => `<i data-on="${setting}" data-past="${past}"></i>`).join("");
}

function tick() {
  if (!game.line.length) return stopGame();
  const setting = game.line.shift();
  game.done.push(setting);
  game.at = game.at.map((state) => SHUFFLE.leads[state][setting]);
  moveTokens();
}

function stopGame() {
  clearInterval(game.timer);
  game.timer = null;
}

function send(word) {
  stopGame();
  Object.assign(game, { line: [...word], done: [] });
  moveTokens();
  game.timer = setInterval(tick, 260);
}

/* The order after a change of places: whoever sits in home seat i goes to home seat change[i]. */
function changed(change) {
  return game.at.map((state) => SHUFFLE.home[change[SHUFFLE.home.indexOf(state)]]);
}

function startShuffle() {
  drawGame();
  const isHome = () => game.at.every((state) => HOME.has(state));
  const ready = (action) => () => {
    if (game.timer) return;
    if (!isHome()) return send(wordTo(SHUFFLE.home));
    action();
  };
  byId("passon").addEventListener("click", ready(() => send(wordTo(changed(SHUFFLE.circle)))));
  byId("swap").addEventListener("click", ready(() => send(wordTo(changed(SHUFFLE.swap)))));
  byId("sort").addEventListener("click", ready(() => send(wordTo(SHUFFLE.home))));
  byId("shuffle").addEventListener("click", () => {
    stopGame();
    game.at = [...SHUFFLE.home].sort(() => Math.random() - 0.5);
    Object.assign(game, { line: [], done: [] });
    moveTokens();
  });
}
