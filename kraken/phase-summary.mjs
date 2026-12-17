import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const rows=name=>JSON.parse(readFileSync('kraken/results/'+name+'.json'));
const live=rows('phase-swim'),free=rows('relative-phase'),tape=rows('phase-tape');
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const data={};
for(const [mode,source] of Object.entries({swim:live,reset:free[0].groups[0].rows,replay:tape[0].groups[0].rows})){
  const r=source.filter(x=>x.q%2===0&&(!x.mode||x.mode==='full'));
  data[mode]=[0,2,4,6].map(q=>r.filter(x=>x.q===q).map(x=>[x.b,x.j,x.period,x.field,x.motor]));
}
let wins=0,total=0;
for(const [layout,v] of Object.entries(tape))for(const [i,g] of v.groups.entries()){
  const other=free[layout].groups[i].rows.filter(r=>r.q%2===0);
  const full=g.rows.filter(r=>r.mode==='full');
  assert.equal(full.length,other.length);
  full.forEach((r,j)=>assert.equal(r.first,other[j].first));
  for(let b=0;b<6;b++){
    const gain=q=>mean(full.filter(r=>r.b===b&&r.q===q).map(r=>r.field));
    wins+=Number(gain(4)>gain(0));total++;
  }
}
console.log('Replay half-cycle wins',wins,total);
writeFileSync('docs/kraken/phase-data.js','window.phaseData='+JSON.stringify(data)+';\n');
