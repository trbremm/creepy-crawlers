// The hive sees only prior observations and a bounded family of explanations.
const {investigate} = require("../docs/recursive-hive/core.js");
const lines = require("node:readline").createInterface({input:process.stdin});
lines.on("line", line => {
  const {size,examples} = JSON.parse(line);
  if (!Number.isInteger(size) || size < 2 || size > 32) throw Error("Probe budget");
  const predict = (model,input) => model !== size && !(input & model);
  const remaining = Array.from({length:size}, (_,i)=>i)
    .filter(x=>!examples.some(row=>row.input===x));
  const models = Array.from({length:size+1}, (_,i)=>i);
  const live = investigate({models,examples,probes:[],predict}).candidates;
  const balance = x => Math.abs(live.reduce((n,m)=>n+(predict(m,x)?1:-1),0));
  remaining.sort((a,b)=>balance(a)-balance(b)||a-b);
  console.log(JSON.stringify(investigate({models,examples,probes:remaining,predict})));
});
