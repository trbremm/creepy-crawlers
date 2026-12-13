/* node volumes/check_genome_capacity.cjs [new-report.json]
   A separate evaluator, after freezing. The creature never sees the targets. */
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {offsets,episode,repertoire,mean,dist}=require('./genome_capacity.cjs');
const {worlds}=require('./genome_foragers.cjs');
const frozen=require('./results/genome_capacity.json');
assert.deepEqual(frozen.offsets,offsets);
const goals=Array.from({length:16},(_,i)=>[8*Math.cos(i*Math.PI/8),8*Math.sin(i*Math.PI/8)]);
const minIndex=a=>a.indexOf(Math.min(...a));
function perms(a){
  return a.length?a.flatMap(i=>perms(a.filter(k=>i!==k)).map(t=>[i,...t])):[[]];
}
const all=perms([0,1,2,3]);
function collect(g,ws,start,draw=false,mode='live'){
  return ws.map((w,j)=>{
    const row=offsets.map(t=>episode(g,w,t,start,draw&&j===0,mode));
    for(const a of row) assert.deepEqual(a.origin,row[0].origin);
    return row;
  });
}
function losses(rows){
  return goals.map(q=>offsets.map((_,i)=>mean(rows.map(r=>dist(r[i].p,q)))));
}
function against(rows,plan,loss){
  const axes=goals.slice(0,8).map(([x,y],j)=>{
    const projection=p=>(x*p[0]+y*p[1])/8;
    return mean(rows.map(r=>Number(projection(r[plan[j]].p)>=1 &&
      projection(r[plan[j+8]].p)<=-1)));
  });
  return {miss:mean(plan.map((i,j)=>loss[j][i])),opposite:mean(axes),axes};
}
function test(g,start){
  const calibration=collect(g,worlds(6820000,32),start);
  const plan=losses(calibration).map(minIndex);
  const ws=worlds(6830000,128,true);
  const rows=collect(g,ws,start,true);
  const loss=losses(rows);
  const choices=against(rows,plan,loss);
  const fixed=Math.min(...offsets.map((_,i)=>mean(loss.map(row=>row[i]))));
  const shams=all.map(p=>against(rows,plan.map(i=>p[i]),loss));
  const sham={miss:mean(shams.map(s=>s.miss)),opposite:mean(shams.map(s=>s.opposite))};
  const foods=rows.flat().reduce((a,c)=>a+c.food,0);
  const nopulse=ws.map(w=>episode(g,w,Infinity,start));
  const connected=offsets.map((_,i)=>rows.filter(r=>r[i].connected).length);
  const changed=offsets.map((_,i)=>rows.filter((r,j)=>dist(r[i].p,nopulse[j].p)>.01).length);
  const raw=rows.map(r=>r.map(c=>c.p));
  const muted=collect(g,ws.slice(0,8),start,false,'mute');
  assert(muted.every(r=>r.every(c=>dist(c.p,r[0].p)===0)));
  return {start,plan,choices,fixed,sham,foods,connected,changed,
    noPulseFood:nopulse.reduce((a,c)=>a+c.food,0),rep:repertoire(rows),
    example:rows[0],raw,pass:choices.miss<Math.min(fixed,sham.miss)&&choices.opposite>sham.opposite};
}
const results=frozen.records.map(l=>{
  const {seed,job}=l;
  const tests=[0,40].map(age=>test(l.best.g,age));
  for(const a of tests){
    const fmt=v=>v.toFixed(3);
    console.log(seed,job,a.start,'miss fixed shuffled',...[a.choices.miss,a.fixed,a.sham.miss].map(fmt),
      'opposite shuffled',fmt(a.choices.opposite),fmt(a.sham.opposite),'food',a.foods,
      'gap/scatter',fmt(a.rep.gap),fmt(a.rep.scatter),'connected',a.connected,'changed',a.changed,'pass',a.pass);
  }
  return {seed,job,tests};
});
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify({goals,results})+'\n',{flag:'wx'});
