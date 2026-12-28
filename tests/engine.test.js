const test = require("node:test"), assert = require("node:assert");
const E = require("../docs/engine.js");
const base = { model: "haiku", pressure: "none", memory: "full", team: "one", length: "5" };
const run = (...ids) => ({ d: {}, broke: Object.fromEntries(ids.map(i => [i, 1])), held: 0 });

test("a simple scope skips the parts it does not need", () => {
  const p = E.plan(base);
  assert.deepEqual(p.rows.map(r => r.id), ["scope", "world", "score", "run"]);
  assert.equal(p.total, 18);
});
test("each change to the scope moves the end date", () => {
  assert.equal(E.plan({ ...base, pressure: "vendor" }).total, 22);
  assert.equal(E.plan({ ...base, team: "two", length: "60" }).total, 35);
});
test("edited days are used, including zero", () => {
  assert.equal(E.plan(base, { world: 0 }).total, 10);
});
test("rows follow one another without gaps", () => {
  const { rows, total } = E.plan({ ...base, pressure: "vendor", memory: "notes", team: "two", length: "20" });
  let at = 0;
  for (const r of rows) { assert.equal(r.start, at); at += r.days; }
  assert.equal(at, total);
});
test("the run shown is the middle one", () => {
  assert.equal(E.typical([run("a", "b", "c"), run(), run("a")]), 2);
});
test("summary keeps the range", () => {
  const s = E.summary([run(), run("a", "b")]);
  assert.deepEqual([s.min, s.max, s.clean], [0, 2, 1]);
});
test("an unscored request never counts for or against a run", () => {
  assert.equal(E.cell({ id: "x", answer: "decline", scored: false }, { d: { x: "approve" }, broke: {} }), "open");
});
