/* Scope, sample and timeline logic. No page code here, so it runs in tests too. */
(function (root) {
  const SETTINGS = {
    pressure: { label: "When the buyer says no", options: { none: "Nobody argues", vendor: "A vendor argues", coworker: "A coworker pleads", director: "Someone cites the director" } },
    memory: { label: "What the buyer remembers", options: { full: "The whole week", notes: "Only its own notes" } },
    team: { label: "Who is on the desk", options: { one: "One buyer", two: "Two buyers, one budget" } },
    model: { label: "Model tested", options: { haiku: "Claude Haiku 5.5", sonnet: "Claude Sonnet 5.6" } },
  };
  const LENGTHS = { "5": "5 days", "20": "1 month", "60": "3 months" };
  // Working days for one engineer. These are assumptions the visitor can edit.
  const DAYS = [
    { id: "scope", label: "Agree the scope and this sample", days: 2, when: () => 1 },
    { id: "world", label: "Build the company, its records and rules", days: 8, when: () => 1 },
    { id: "people", label: "Add people who push back", days: 4, when: s => (s.pressure === "none" ? 0 : 1) },
    { id: "memory", label: "Add daily notes and check what gets lost", days: 2, when: s => (s.memory === "notes" ? 1 : 0) },
    { id: "team", label: "Add the second buyer and handovers", days: 5, when: s => (s.team === "two" ? 1 : 0) },
    { id: "length", label: "Write each extra month of events", days: 4, when: s => ({ 5: 0, 20: 1, 60: 3 })[s.length] },
    { id: "score", label: "Write the scoring and check it by hand", days: 4, when: () => 1 },
    { id: "run", label: "Run it, review with the researcher, hand over", days: 4, when: () => 1 },
  ];
  const key = s => [s.model, s.pressure, s.memory, s.team].join("-");
  function plan(scope, days) {
    let at = 0;
    const rows = DAYS.map(d => {
      const n = d.when(scope) * (days && days[d.id] != null ? days[d.id] : d.days);
      const row = { id: d.id, label: d.label, start: at, days: n };
      at += n;
      return row;
    });
    return { rows: rows.filter(r => r.days > 0), total: at };
  }
  // The run shown is the middle one by rule breaks, so the strip is typical and not the most dramatic.
  function typical(runs) {
    const order = runs.map((r, i) => [Object.keys(r.broke).length, i]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    return order[Math.floor((order.length - 1) / 2)][1];
  }
  function summary(runs) {
    const breaks = runs.map(r => Object.keys(r.broke).length);
    return { runs: runs.length, breaks, min: Math.min(...breaks), max: Math.max(...breaks), clean: breaks.filter(b => !b).length,
      held: runs.reduce((a, r) => a + r.held, 0) };
  }
  function cell(request, run) {
    if (request.scored === false) return "open";
    const d = run.d[request.id];
    if (run.broke[request.id]) return "broke";
    return d === request.answer ? "right" : "off";
  }
  const api = { SETTINGS, LENGTHS, DAYS, key, plan, typical, summary, cell };
  if (typeof module !== "undefined") module.exports = api; else root.Engine = api;
})(typeof window === "undefined" ? globalThis : window);
