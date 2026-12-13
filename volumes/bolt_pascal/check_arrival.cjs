'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs');
const {rows,cuts}=require('./results/arrival.json'),old=require('./results/timing.json');
assert.deepEqual(cuts,old.cuts);
const starts=rows.filter(r=>r.cmd);
const cases=starts.flatMap(({opts,cmd,cases})=>{
  assert.equal(new Set(cases.map(q=>[q.end,q.dir,q.fault].join('/'))).size,22);
  for(const q of cases){
    assert.deepEqual(q.packets.slice(0,6),cases[0].packets.slice(0,6));
    assert.equal(q.slot.sent,50*Math.sign(cmd));
  }
  return cases.map(q=>({...q,world:opts.world}));
});
function controller(schedule,jitter,delay,cmd,anchor,read){
 const capture=schedule+jitter,arrival=capture+delay;
 if(arrival>100)return 'late';
 const packet=read(capture);
 if((packet.x-anchor)*cmd>=0)return 'direction';
 return packet.a[0]*Math.sign(cmd)<=cuts[schedule===80?0:1]?'retry':'hold';
}
function analyze(schedule,jitter,delay){
 const capture=schedule+jitter,arrival=capture+delay;
 const actions=cases.map(q=>{
   const event=controller(schedule,jitter,delay,q.cmd,q.packets[5].x,t=>{
     assert(t+delay<=100&&t%20===0);
     return q.packets[5+t/20];
   });
   const act=event==='retry',final=act?q.half:q.zero;
   return {event,act,world:q.world,phase:q.end,time:q.end*20,fault:q.fault,final,base:q.zero,
     wrong:act?q.slot.wrong:0,missed:!act&&q.zero>=0&&q.half<0};
 });
 function summarize(a){
   const sum=f=>a.reduce((z,q)=>z+Number(f(q)),0);
   const win=q=>q.final<0&&q.base>=0;
   return {n:a.length,late:sum(q=>q.event==='late'),veto:sum(q=>q.event==='direction'),acts:sum(q=>q.act),
     returns:sum(q=>q.final<0),rescues:sum(win),losses:sum(q=>q.base<0&&q.final>=0),missed:sum(q=>q.missed),
     wrong:sum(q=>q.wrong),mm:1000*sum(q=>q.base-q.final)/a.length,worlds:[...new Set(a.filter(win).map(q=>q.world))]};
 }
 return {schedule,jitter,delay,capture,arrival,...summarize(actions),
  phase:[0,1,2,3,4,5].map(t=>summarize(actions.filter(q=>q.phase===t))),
  byWorld:starts.map(r=>summarize(actions.filter(q=>q.world===r.opts.world)))};
}
const grid=[];
for(const schedule of [80,100])for(const jitter of [-20,0,20])for(const delay of [0,10,20,30]){
 const g=analyze(schedule,jitter,delay); grid.push(g);
 if(g.arrival>100)assert(g.late===cases.length&&g.acts===0&&g.mm===0);
 if(delay===0)console.log(schedule,jitter,g.capture,g.acts,g.veto,g.returns,g.rescues,g.losses,g.wrong,g.mm,g.worlds,g.phase.map(p=>p.rescues));
}
const summary={eligible:starts.length,base:cases.filter(q=>q.zero<0).length,always:cases.filter(q=>q.half<0).length,
 eligibleSeeds:starts.map(r=>r.opts.seed),grid};
console.log(summary.eligible,summary.base,summary.always,summary.eligibleSeeds);
fs.writeFileSync(process.argv[2],JSON.stringify(summary),{flag:'wx'});
