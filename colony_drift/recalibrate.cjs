"use strict";
// Replay every reachable one-encounter transition with the original receiver.
const {run,menus} = require("./twins.cjs");
const C = require("../docs/colony/colony.js");
const genes = require("./risk.json").genomes;
const actions = {age:genes["(1, 7)"], pooled:genes["(4, 4)"]};
const table = {};
for (const [name,gate] of Object.entries(actions))
  for (const age of [0,1]) for (const clock of [1,2]) for (const swap of [0,1]) {
    const input = [age ^ swap,clock-1,1];
    const action = C.read(gate.buy,input) ? "probe" : C.read(gate.flip,input) ? "flip" : "wait";
    // The choice is fixed before creating either hidden twin.
    table[[name,age,clock,swap]] = ["10","00"].map(gene=>({
      action,...run(gene,age?4:1,menus.open,clock,action)
    }));
  }
console.log(JSON.stringify(table));
