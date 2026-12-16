'use strict';
const assert = require('node:assert/strict');
const {scenes, moves, run} = require('../../volumes/sex_predator.cjs');
const {lines} = require('../../volumes/results/sex_predator_freeze.json');
const rows = [];
for (const {id,start,g} of lines.filter(l => l.sex && l.independent)) {
  const m = moves(g);
  for (const [scene,s] of scenes(10399,64,false).entries()) {
    for (const safe of [false,true]) {
      function measure(threshold) {
        const trace = [];
        const {n,alive} = run(m,s,safe,'live',trace,threshold);
        if (threshold === .012) assert.deepEqual(run(m,s,safe),{n,alive});
        const close = trace.filter(z => !safe && !z.dead &&
          Math.hypot(z.x-z.px,z.y-z.py)<1.5).length;
        const cues = new Set(trace.map(z => z.food).filter(c => c!==4)).size;
        return [n,alive,close,cues];
      }
      const before = measure(.012), after = measure(.006);
      const [food,survival,close,cues] = after.map((v,i)=>v-before[i]);
      // Cap food at one signed meal. Charge upkeep once, even if caught.
      rows.push({id,start,scene,safe,before,after,
        delta:[Math.sign(food),survival,-.15,-close/80,cues/8]});
    }
  }
}
process.stdout.write(JSON.stringify(rows));
