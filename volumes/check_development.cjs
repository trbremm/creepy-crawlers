/* One diagnostic on the frozen runs. No change to the selection score. */
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {scenes,swim}=require('./development.cjs');
const {lines}=require('./results/development_freeze.json');
const original=require('./results/development_test.json');
const ws=scenes(original.seed,64);
const results=lines.map(({selected},index)=>{
  const g=selected.genome;
  const row={seed:selected.seed,identical:0,negative:0,nearWarm:0,nearCold:0,wrongCold:0,
    duringGrowth:0,birthOnly:0,warmOnly:0,late:0};
  for(const w of ws){
    const warm=[],attach=[],cold=[];
    const a=swim(g,w,'normal',warm),b=swim(g,w,'attach',attach);
    const birth=swim(g,w,'birth');
    swim(g,w,'cold',cold);
    assert.equal(b.at,null);
    assert(a.at>0);
    // Exclude the two private fields which necessarily use different encodings.
    const observable=frames=>frames.map(({stage,state,...f})=>f);
    assert.deepEqual(observable(warm),observable(attach));
    row.identical++;
    row.late+=a.late;
    if(warm.some(f=>!f.stage && f.count>0 && f.bites.length))row.duringGrowth++;
    if(a.late>birth.late)row.warmOnly++;
    if(a.late<birth.late)row.birthOnly++;
    if(w.taste===-1){
      row.negative++;
      const near=(frames,flavor)=>frames.some(f=>
        (f.x-w.x)**2+(f.y-(w.top===flavor?w.y:-w.y))**2<=.62**2);
      row.nearWarm+=Number(near(warm,-1));
      row.nearCold+=Number(near(cold,-1));
      row.wrongCold+=Number(near(cold,1));
    }
  }
  assert.equal(row.late,original.lines[index].results.normal.late);
  return row;
});
console.table(results);
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(results,null,2)+'\n',{flag:'wx'});
