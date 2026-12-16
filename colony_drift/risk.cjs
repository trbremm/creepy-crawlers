"use strict";
const {run,menus} = require("./twins.cjs");
const C = require("../docs/colony/colony.js");
const assert = require("node:assert/strict");
const input = JSON.parse(require("node:fs").readFileSync(0,"utf8"));
const ages = [1,4], genes = ["10","00"];
if (input.train) {
  // The learner receives ordinary feedback and the prior prediction only.
  const practice = input.train.map((counts, i) => counts.map((k, a) =>
    Array.from({length:8}, (_,j) => {
      const t = run(genes[+((5*j+i)%8 < k)], ages[a], menus.open, 1, "wait");
      return [t.forecasts[0], t.outcomes[0], t.loss];
    })));
  console.log(JSON.stringify(practice));
} else {
  const traces = [];
  for (const [label, gates] of Object.entries(input.frozen)) {
    for (const [a,age] of ages.entries()) for (const exposed of [1,2])
      for (const [access,menu] of Object.entries(menus)) {
        const pins = [a, exposed-1, +(access==="open")];
        const action = C.read(gates.buy,pins) ? "probe" :
          C.read(gates.flip,pins) ? "flip" : "wait";
        const twins = genes.map(gene=>run(gene,age,menu,exposed,action));
        assert.equal(twins[0].probe,twins[1].probe);
        traces.push({label,age,exposed,access,action,twins});
      }
  }
  console.log(JSON.stringify(traces));
}
