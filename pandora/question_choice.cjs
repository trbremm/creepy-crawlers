// Restricted worker. Each probe is a list of possible answer bins for each
// surviving model. No library, model names, addresses or observations.
'use strict';
const fs = require('node:fs');
const probes = JSON.parse(fs.readFileSync(0,'utf8'));
if (!Array.isArray(probes) || !probes.length || probes.length>4096)
  throw Error('Invalid probes');
const n = probes[0].length;
if (!Number.isInteger(n) || n<2 || n>128) throw Error('Invalid model count');
const worst = probes.map(rows => {
  if (!Array.isArray(rows) || rows.length!==n) throw Error('Incomplete predictions');
  const counts = new Map();
  for (const bins of rows) {
    if (!Array.isArray(bins) || !bins.length || bins.length>16 ||
        !bins.every(b=>Number.isSafeInteger(b) && b>=0)) throw Error('Invalid bins');
    for (const b of new Set(bins)) counts.set(b,(counts.get(b)||0)+1);
  }
  return Math.max(...counts.values());
});
const best = Math.min(...worst);
console.log(JSON.stringify({worst, choices:worst.flatMap((w,i)=>w===best&&w<n?[i]:[])}));
