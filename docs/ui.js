"use strict";
const $ = id => document.getElementById(id);
const value = id => Number($(id).value);
const cases = {
  recovery: ["Is it safe to retry?", "Reply timeline", "agent-handoffs"],
  battery: ["Did battery use change?", "Two discharge intervals", "android-battery-diagnostics"],
  capacity: ["Which jobs can start?", "One scheduling wave", "build-scheduling"]
};
let active, chosen;
function range(id, label, low, high, initial, unit) {
  return `<label for="${id}">${label}<output for="${id}" id="${id}Out"></output></label>
    <input type="range" id="${id}" min="${low}" max="${high}" value="${initial}" data-unit="${unit}">`;
}
function openCase(name) {
  active = name;
  chosen = null;
  const [title, label, anchor] = cases[name];
  $("title").textContent = title;
  $("label").textContent = label;
  $("notes").href = "https://github.com/brenopoubel0324/agent-engineering-playbook/blob/main/engineering-cases.md#" + anchor;
  document.querySelectorAll("[data-case]").forEach(b => b.setAttribute("aria-pressed", b.dataset.case === name));
  if (name === "recovery") {
    $("inputs").innerHTML = range("delay", "First reply", 1, 12, 6, "s") +
      '<label for="event">After the first reply</label><select id="event"><option value="single">No more replies</option><option value="duplicate" selected>Replay the same reply</option><option value="conflict">Send a conflicting reply</option></select>';
  } else if (name === "battery") {
    $("inputs").innerHTML = range("charge", "B · Charge lost", 0, 48, 24, "mAh") +
      range("hours", "B · Duration", 1, 4, 2, "h") + range("lock", "B · Wake lock", 0, 60, 4, "min");
  } else {
    $("inputs").innerHTML = range("free", "Free space", 0, 60, 40, "GiB") +
      range("margin", "Protected margin", 0, 40, 30, "GiB");
  }
  render();
}
function result(title, explanation) {
  $("result").innerHTML = `<h3>${title}</h3><p>${explanation}</p>`;
}
function timeline() {
  const delay = value("delay"), event = $("event").value;
  const r = lab.recovery(delay, event, chosen);
  const x = 24 + 29 * delay;
  const last = event === "single" ? x : x + 29;
  const color = r.held ? "#ffd295" : "#8aebc5";
  $("chart").innerHTML = `<svg viewBox="0 0 430 139" aria-label="One send. Deadline 5 seconds. First reply at ${delay} seconds." role="img">
    <path d="M24 70H401" stroke="#53717a" stroke-width="2"/>
    <path d="M24 70H${last}" stroke="${color}" stroke-width="3"/>
    <path d="M169 34V95" stroke="#ffd295" stroke-dasharray="4 4"/>
    <g fill="#d1e3e5" text-anchor="middle">
      <text x="24" y="26">Sent</text><text x="169" y="26" fill="#ffd295">5 s limit</text>
      <text x="24" y="112">0 s</text><text x="${x}" y="112">${delay} s</text>
    </g>
    <circle cx="24" cy="70" r="6" fill="#fff"/>
    <circle cx="${x}" cy="70" r="11" fill="#8aebc5"/>
    <text x="${x}" y="75" text-anchor="middle" fill="#122f39">A</text>
    ${event === "single" ? "" : `<circle cx="${last}" cy="70" r="11" fill="${event === "conflict" ? "#ffd295" : "#8aebc5"}"/><text x="${last}" y="75" text-anchor="middle" fill="#122f39">${event === "conflict" ? "B" : "A"}</text>`}
    </svg><div class="legend"><span>1 send · ${event === "single" ? "1 reply" : "2 replies"}</span><b>${r.held ? "0 available" : "1 available"}</b></div>`;
  $("resolve").hidden = !r.held;
  const timing = r.late ? "The caller timed out. A second send was blocked." : "Reply A arrived within the limit.";
  result(r.held ? "Hold for review" : chosen ? "Reply " + chosen + " selected" : r.late ? "Late reply recovered" : "Reply arrived on time",
    timing + " " + (r.held ? "A and B disagree. Choose which reply to keep for review." :
      chosen ? "The conflict was reconciled explicitly." : event === "duplicate" ? "The duplicate was ignored." : "No retry is needed."));
}
function compare() {
  const a = lab.battery(24, 2, 18), b = lab.battery(value("charge"), value("hours"), value("lock"));
  $("chart").innerHTML = [a,b].map((s,i) =>
    `<div class="row"><strong>${i ? "B" : "A · Reference"} · ${s.current.toFixed(1)} mA</strong><span>${s.charge} mAh / ${s.hours} h</span></div>
     <div class="track"><i style="width:${s.current / 48 * 100}%"></i></div>`).join("") +
     `<div class="legend"><span>Wake lock · A 18 min / B ${b.minutes} min</span><b>Wh unknown</b></div>`;
  result(b.current === a.current ? "Same mean current" : b.current < a.current ? "Lower mean current in B" : "Higher mean current in B",
    "Charge lost divided by hours gives mean discharge current. Wake-lock time alone cannot establish energy savings.");
}
function queue() {
  const jobs = lab.capacity(value("free"), value("margin"));
  $("chart").innerHTML = jobs.map(j => `<div class="row"><span>${j.name} · ${j.peak} GiB</span><b class="${j.reason === "ADMIT" ? "" : "wait"}">${j.reason}</b></div>`).join("");
  const count = jobs.filter(j => j.reason === "ADMIT").length;
  result(`${count} of 5 admitted · ${jobs[4].free} GiB left`,
    "Package and lint share a workspace. Both watch tests need the same watch. Reviewing an existing report needs no disk reservation.");
}
function render() {
  document.querySelectorAll("input").forEach(el => {
    const text = el.value + " " + el.dataset.unit;
    $(el.id + "Out").textContent = text;
    el.setAttribute("aria-valuetext", text);
  });
  $("resolve").hidden = true;
  ({recovery: timeline, battery: compare, capacity: queue})[active]();
}
$("inputs").addEventListener("input", () => { chosen = null; render(); });
document.querySelectorAll("[data-pick]").forEach(b => b.onclick = () => {
  chosen = b.dataset.pick;
  render();
  $("event").focus();
});
document.querySelectorAll("[data-case]").forEach(b => b.onclick = () => openCase(b.dataset.case));
$("reset").onclick = () => openCase(active);
openCase("recovery");
