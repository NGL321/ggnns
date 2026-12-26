/* A card for each rule: before, after, and why. */
function drawRules() {
  byId("rules").innerHTML = RULES.map((rule) => `<article class="pane rule">
    <h3>${rule.title}</h3>
    <div class="sides"><div>${drawPolymer(rule.before)}<code>${rule.before.name}</code></div><b aria-label="means the same as">=</b><div>${drawPolymer(rule.after)}<code>${rule.after.name}</code></div></div>
    <p>${rule.why}</p>
    <p class="note">${rule.used ? `Used in ${plural(rule.used, "polymer")}` : "Used in all of them"}</p>
  </article>`).join("");
}
