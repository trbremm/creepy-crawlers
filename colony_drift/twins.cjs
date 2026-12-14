"use strict";
const assert = require("node:assert/strict");
const C = require("../docs/colony/colony.js");
const I = require("../docs/colony/inquiry.js");
const {tree} = require("../colony/scientist.json");
const {stale, decisions} = require.main === module
  ? JSON.parse(require("node:fs").readFileSync(0, "utf8"))
  : {stale:require("./evidence.json").stale, decisions:require("./evidence.json").compiled.vector};
const [source, sink] = C.anatomy[0];
const world = C.world(1);
const rows = C.rows(3);
const menus = {open: rows, hidden: rows.filter(row => C.read(source, row) === 1)};
const jobs = [rows[0], rows[6]];
const price = 3;

function ask(session, row) {
  const t = world.sense(row);
  const r = session.ask("a", t.wire);
  assert(session.valid(r));
  return {row, y: r.output, pass: t.accept(r.output)};
}

// Only the host sees the current gene. No judge or live board enters this choice.
function choose(policy, history, menu, exposed) {
  const age = history[0].age;
  const buy = {
    probe: true, wait: false, always: true, young: age === 1, old: age === 4,
    exposure: decisions[2 * Number(price === 3) + Number(exposed === 2)] === "1"
  }[policy];
  if (!buy) return null;
  // Reopen the at-risk wire in the host, reuse the inherited sensitivity test.
  const seen = history.slice(1).map(h => C.read(source, h.row));
  const index = I.choose(tree, menu, seen, sink, source).index;
  if (index >= 0) return menu[index];
  // Force the unconditional probe controls to pay even on a useless menu.
  return ["probe","exposure"].includes(policy) ? null : menu[0];
}

function run(gene, age, menu, exposed, policy) {
  const provider = {id: "a", gene: "10"};
  const setup = C.session([provider], {price});
  const first = ask(setup, rows[0]);
  provider.gene = gene;
  const second = ask(setup, rows[2]);
  assert.deepEqual([first, second], stale.history);
  assert.equal(setup.cost, 6);
  const history = [{...first, age}, {...second, age: 0}];
  const row = choose(policy, history, menu, exposed);
  const review = C.session([provider], {price, limit: 1, budget: price});
  const test = row && ask(review, row);
  const memory = new Map(history.map(h => [C.read(source, h.row), h.y]));
  if (policy === "flip") memory.set(0, 1 - memory.get(0));
  if (test) memory.set(C.read(source, test.row), test.y);
  const forecasts = [], outcomes = [];
  let errors = 0;
  for (const job of jobs) {
    const t = world.sense(job);
    const prediction = t.consume(memory.get(t.wire[0]));
    forecasts.push(prediction);
    const outcome = t.consume(C.read([gene, "x"], t.wire));
    outcomes.push(outcome);
    errors += Number(prediction !== outcome);
    // Both scored jobs have override off. The free outcome identifies this reply.
    if (outcomes.length === exposed) memory.set(t.wire[0], outcome);
  }
  return {probe: row?.join("") ?? null, reply: test?.y ?? null,
          forecasts: forecasts.join(""), outcomes: outcomes.join(""), errors,
          calls: Number(Boolean(test)), charge: review.cost, loss: review.cost + 4 * errors};
}

module.exports = {run, menus};
if (require.main === module) main();

function main() {
  const totals = {}, traces = [];
  for (const [access, menu] of Object.entries(menus)) {
    totals[access] = {};
    for (const policy of ["wait", "always", "young", "old", "exposure"]) {
      const sum = {errors: 0, calls: 0, charge: 0, loss: 0};
      for (const age of [1, 4]) for (const exposed of [1, 2]) {
        const pair = ["10", "00"].map(gene => run(gene, age, menu, exposed, policy));
        assert.equal(pair[0].probe, pair[1].probe);
        if (access === "hidden") assert.equal(pair[0].reply, pair[1].reply);
        for (const trial of pair) for (const field of Object.keys(sum)) sum[field] += trial[field];
        traces.push({access, policy, age, exposed, stationary: pair[0], switched: pair[1]});
      }
      totals[access][policy] = sum;
    }
  }
  console.log(JSON.stringify({totals, traces}));
}
