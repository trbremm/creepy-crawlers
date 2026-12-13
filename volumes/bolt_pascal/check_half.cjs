'use strict';
const {sim}=require('./half.cjs'),fs=require('node:fs'),assert=require('node:assert/strict');
const a=require('./results/half.json'),old=require('./results/expire.json');
const summary=[];
for(const [i,r] of a.entries()){
 if(!r.fresh){
  for(const channel of ['drop','lost'])for(const f of [0,100]){
    const prev=old[i][channel][f?'latch':'expire'].stops[0];
    assert.equal((r.ineligible??r[channel][f]).final,prev.final);
  }
 }
 if(r.ineligible)continue;
 for(const channel of ['drop','lost']){
   for(const f of [0,50,100]){
     const q=r[channel][f],s=q.slots[1];
     assert.deepEqual(q.slots[0],r[channel][0].slots[0]);
     assert.equal(s.v,r[channel][0].slots[1].v);
     assert.equal(s.effort,5*s.sent**2);
     assert.equal(s.wrongForce,s.wrong*Math.abs(s.sent));
   }
 }
}
for(const fresh of [false,true]){
 const all=a.filter(r=>r.fresh===fresh),d=all.filter(r=>!r.ineligible);
 const cues=Array.from({length:5},(_,i)=>all.filter(r=>(r.ineligible??r.drop[0]).cues[i].includes(r.opts.taps[1])).length);
 const any=Array.from({length:5},(_,i)=>all.filter(r=>(r.ineligible??r.drop[0]).cues[i].length).length);
 console.log({fresh,n:all.length,eligible:d.length,cues,any});
 const stats={fresh,n:all.length,eligible:d.length,cues,any};
 for(const channel of ['drop','lost']){
  stats[channel]=[];
  for(const f of [0,50,100]){
   const sum=g=>d.reduce((z,r)=>z+Number(g(r[channel][f],r[channel][0],r[channel][50])),0);
   const s={f,ok:sum(x=>x.final<0),rescued:sum((x,b)=>x.final<0&&b.final>=0),lost:sum((x,b)=>x.final>=0&&b.final<0),
    rescuedVsHalf:sum((x,b,h)=>x.final<0&&h.final>=0),lostVsHalf:sum((x,b,h)=>x.final>=0&&h.final<0),
    effort:sum(x=>x.slots[1].effort)/d.length,wrong:sum(x=>x.slots[1].wrong),wrongForce:sum(x=>x.slots[1].wrongForce),
    dead:sum(x=>x.slots[1].rest),mm:1000*sum((x,b)=>b.final-x.final)/d.length,travel:sum(x=>x.travel)/d.length};
   stats[channel].push(s);
   console.log(channel,Object.values(s).join(' '));
  }
 }
 summary.push(stats);
}
for(const r of a.filter(r=>r.fresh&&!r.ineligible)){
 for(const f of [0,50,100]){
   const reject=sim(r.opts,'reject',f,'explicit');
   assert.equal(reject.final,r.drop[f].final);
   const received=sim(r.opts,'ok',f,'explicit');
   assert.equal(received.final,r.lost[0].final);
 }
 for(const channel of ['drop','lost']){
  const aligned=sim(r.opts,channel,50,'aligned');
  assert.deepEqual(aligned,r[channel][50]);
  const missing=sim(r.opts,channel,100,'explicit');
  assert.deepEqual(missing,r[channel][0]);
 }
}
fs.writeFileSync(process.argv[2],JSON.stringify(summary,null,2),{flag:'wx'});
