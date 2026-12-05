(() => {
  "use strict";
  const storageKey = "hft-guide.progress.v1";
  let completed = {};
  function readProgress() {
    try {
      const value = JSON.parse(localStorage.getItem(storageKey) || "{}");
      return value && typeof value === "object" && !Array.isArray(value) ? value : {};
    } catch { return {}; }
  }
  function paint(button) {
    const checked = completed[button.dataset.check] === true;
    button.textContent = checked ? "[x]" : "[ ]";
    button.setAttribute("aria-checked", String(checked));
  }
  completed = readProgress();
  const checks = [...document.querySelectorAll("[data-check]")];
  checks.forEach(button => {
    paint(button);
    button.addEventListener("click", () => {
      const key = button.dataset.check;
      if (completed[key]) delete completed[key]; else completed[key] = true;
      try { localStorage.setItem(storageKey, JSON.stringify(completed)); } catch {}
      paint(button);
    });
  });
  window.addEventListener("storage", event => {
    if (event.key === storageKey || event.key === null) {
      completed = readProgress();
      checks.forEach(paint);
    }
  });
  if (document.body.dataset.page === "roadmap" && location.hash === "#project") location.replace("project/index.html");
  if (document.body.dataset.page === "roadmap" && location.hash === "#reading") location.replace("reading/index.html");
  const inputs = ["clock", "cycles", "wait"].map(id => document.getElementById(id));
  const output = document.getElementById("latency");
  if (output && inputs.every(Boolean)) {
    function updateLatency() {
      if (inputs.some(input => !input.value || !input.validity.valid)) {
        output.value = "Enter a positive clock rate and whole cycle counts.";
        return;
      }
      const [clock, cycles, wait] = inputs.map(input => input.valueAsNumber);
      const latency = (cycles + wait) * 1000 / clock;
      output.value = Number.isFinite(latency)
        ? latency.toLocaleString(undefined, { maximumFractionDigits: 3 }) + " ns"
        : "Enter a positive clock rate and whole cycle counts.";
    }
    inputs.forEach(input => input.addEventListener("input", updateLatency));
    updateLatency();
  }
})();