/* A small network learns to predict one signal, and then another. */
const lesson = { at: 0, view: "loop", playing: null };
const snapshots = [...PREDICTION.first.map((one) => ({ ...one, signal: 0 })), ...PREDICTION.second.map((one) => ({ ...one, signal: 1 }))];

function showLesson() {
  const now = snapshots[lesson.at];
  byId("plane").innerHTML = drawPlane(now[lesson.view], PREDICTION.rhythms[now.signal], "Eigenvalues of the network, and rings where the signal has its own");
  byId("lesson").value = lesson.at;
  byId("lessonsays").textContent = `${now.signal ? "Second" : "First"} signal, after ${plural((lesson.at - now.signal * PREDICTION.first.length) * PREDICTION.every, "round")}: it misses ${now.error >= 1 ? "more than all" : `${(100 * now.error).toFixed(1)}%`} of what can vary.`;
  pressOne(document.querySelectorAll("[data-view]"), (button) => button.dataset.view === lesson.view);
}

function playLesson() {
  clearInterval(lesson.playing);
  if (lesson.playing) {
    lesson.playing = null;
  } else {
    if (lesson.at === snapshots.length - 1) lesson.at = 0;
    lesson.playing = setInterval(() => {
      lesson.at++;
      if (lesson.at >= snapshots.length - 1) playLesson();
      showLesson();
    }, 180);
  }
  byId("playlesson").textContent = lesson.playing ? "Stop" : "Train it";
}

function startTraining() {
  byId("lesson").max = snapshots.length - 1;
  byId("lesson").addEventListener("input", ({ target }) => ((lesson.at = Number(target.value)), showLesson()));
  byId("playlesson").addEventListener("click", playLesson);
  for (const button of document.querySelectorAll("[data-view]")) button.addEventListener("click", () => ((lesson.view = button.dataset.view), showLesson()));
  const [truth, said] = PREDICTION.free;
  byId("free").innerHTML = drawLines([[truth, "var(--mute)", 4], [said, "var(--pos)", 1.8]], { name: "The signal, and what the network says when it only hears itself", shade: PREDICTION.heard });
  byId("cueoff").innerHTML = drawPlane(PREDICTION.cueoff, [PREDICTION.cued[0]], "Eigenvalues while the cue is off");
  byId("cueon").innerHTML = drawPlane(PREDICTION.cueon, [PREDICTION.cued[1]], "Eigenvalues while the cue is on");
  lesson.at = PREDICTION.first.length - 1;
  showLesson();
}
