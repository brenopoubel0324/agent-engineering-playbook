// Pure functions shared by the static UI and Node tests.
(function (root) {
  function recovery(delay, event, chosen = null) {
    if (!Number.isInteger(delay) || delay < 1 || delay > 12) throw RangeError("Delay");
    if (!["single", "duplicate", "conflict"].includes(event)) throw RangeError("Event");
    if (chosen !== null && (event !== "conflict" || !["A", "B"].includes(chosen))) {
      throw RangeError("Choose one conflicting result");
    }
    const held = event === "conflict" && !chosen;
    return {late: delay > 5, sends: 1, held, accepted: held ? null : (chosen || "A")};
  }

  function battery(charge, hours, minutes) {
    if (![charge, hours, minutes].every(Number.isFinite) || hours <= 0 ||
        charge < 0 || minutes < 0 || minutes > hours * 60) throw RangeError("Interval");
    return {charge, hours, minutes, current: charge / hours, energy: null};
  }

  function capacity(free, margin) {
    if (![free, margin].every(x => Number.isFinite(x) && x >= 0)) throw RangeError("Disk");
    const workspaces = new Set(), devices = new Set();
    return [
      ["Package", 8, "mobile", ""],
      ["Lint", 1, "mobile", ""],
      ["Watch test", 2, "wear", "watch"],
      ["Tile test", 2, "tiles", "watch"],
      ["Review existing report", 0, "", "", true]
    ].map(([name, peak, workspace, device, readOnly]) => {
      let reason = "ADMIT";
      if (workspace && workspaces.has(workspace)) reason = "WAIT: workspace busy";
      else if (device && devices.has(device)) reason = "WAIT: device busy";
      else if (!readOnly && free - peak < margin) reason = "WAIT: disk margin";
      else {
        free -= peak;
        if (workspace) workspaces.add(workspace);
        if (device) devices.add(device);
      }
      return {name, peak, reason, free};
    });
  }
  const api = {recovery, battery, capacity};
  if (typeof module !== "undefined") module.exports = api;
  else root.lab = api;
})(globalThis);
