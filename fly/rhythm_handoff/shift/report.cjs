'use strict';
const fs=require('node:fs');
const assert=require('node:assert/strict');
const rows=require('./middle-replay.json');
const result=[];
for(const [j,{name}] of rows[0].steps.entries()){
  const row={name};
  for(const group of ['old','new']){
    const ts=rows.filter(r=>r.group===group).map(r=>r.steps[j]);
    const sum=k=>ts.reduce((s,r)=>s+r[k],0);
    assert.equal(sum('rises'),group==='old'?124:168);
    row[group]=Math.sqrt(sum('error')/sum('rises'));
    row[group+'Bad']=sum('bad');
    row[group+'Quiet']=Math.sqrt(sum('energy')/sum('quiet'));
  }
  const [id,n]=name.split('-');
  if(n){
    const fn=require('./middle.cjs')(id,n);
    const means=[];
    for(const strength of [.12,.36,.6]){
      let total=0;
      for(let i=0;i<120;i++){
        const frame=t=>Array.from({length:12},(_,k)=>({v:.05+strength*Math.exp(-.5*((((k-i/10-t+18)%12)-6)/.55)**2)}));
        total+=fn(frame(0),frame(.04));
      }
      means.push(total/120);
    }
    row.means=means;
    row.gap=Math.abs(means[2]-means[0]);
  }
  const file='panel-'+name+'-live.json';
  if(fs.existsSync(file)){
    const live=require('./'+file);
    row.live=live.map(r=>r.results.filter(v=>v.pass).length);
    row.safe=live.flatMap(r=>r.results).filter(v=>v.safe).length;
    row.capture=live[0].results.reduce((s,r)=>s+r.capture,0)/12;
  }
  result.push(row);
}
for(const id of new Set(result.map(r=>r.name.split('-')[0]))){
  const set=result.filter(r=>r.name.split('-')[0]===id);
  const list=k=>set.map(r=>r[k]?.toFixed(3)).join('/');
  console.log(id,list('old'),list('new'),list('gap'),list('capture'));
}
fs.writeFileSync('report.json',JSON.stringify(result,null,2));
