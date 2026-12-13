'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const data=require('./results/clock.json'),{cut}=require('./results/observable_exam.json');
const {Memory}=require('./snapshot/docs/bolt/echo.js');
function admission(r,phase,delay,age,missing){
 const t=r.opts.taps[1],deadline=t*20-delay;
 const first=[];
 for(let k=phase;k*20<=deadline;k+=5)first.push(k);
 if(missing==='anchor')first.pop();
 const [w,b]=global.KnockPorts[r.opts.seed].onset,m=new Memory(r.opts.seed);
 const events=[],late=[];
 let last,high=false;
 for(let k=0;k*20<=deadline;k++){
   let pulse=false;
   if(first.includes(k)){
     const a=r.prior[k].a;
     const now=!!last&&w*Math.hypot(a[0]-last[0],a[1]-last[1])+b>0;
     pulse=now&&!high&&k-(events.at(-1)??-Infinity)>=6;
     if(pulse)events.push(k);
     last=a;high=now;
   }
   if(m.step(pulse)[1]&&pulse&&m.line.subarray(40,50).some(Boolean))late.push(k);
 }
 const k=first.at(-1),fresh=(t-k)*20<=age&&first.at(-2)===k-5;
 const p=r.prior[k].x-r.prior[k-5].x;
 const cmd=fresh&&Math.abs(p)>=8?-100*Math.sign(p):0;
 const cue=late.includes(t);
 if(cue)assert.deepEqual(events,r.opts.taps);
 return {cmd,cue,k,fresh};
}
function measure(aligned,phase,transport,compute,motor,age,missing){
 const delay=transport+compute+motor,recs=data.filter(r=>r.aligned===aligned);
 let counts={starts:0,cue:0,eligible:0,joint:0,oldEligible:0,matched:0,added:0,lost:0,anchor:0,follow:0,n:0,zero:0,pilot:0,retry:0,rescues:0,losses:0,wrong:0,full:0,initial:0,jointRetry:0,jointRescue:0,jointLoss:0};
 for(const r of recs){
  const t=r.opts.taps[1],{cmd,cue,k,fresh}=admission(r,phase,delay,age,missing);
  const same=!!cmd&&cmd===r.cmd;
  counts.starts++;counts.cue+=+cue;counts.eligible+=+!!cmd;counts.joint+=+(cue&&!!cmd);
  counts.oldEligible+=+!!r.cmd;counts.matched+=+same;counts.added+=+(!r.cmd&&!!cmd);counts.lost+=+(!!r.cmd&&!same);
  counts.anchor+=+fresh;
  if(cue)assert.equal(r.cmd,cmd);
  if(!r.cmd)continue;
  let after;
  for(let j=t+1;j<=t+5;j++)if(j%5===phase&&(j-t)*20+delay<=100&&100-(j-t)*20<=age&&missing!=='follow')after=j;
  if(same&&after)counts.follow++;
  for(const q of r.cases){
    let act=false;
    if(same&&after){
      assert(after-k===5);
      const sample=q.post[after-t-1];
      act=(sample.x-r.prior[k].x)*cmd<0&&sample.a[0]*Math.sign(cmd)<=cut;
    }
    const retry=act?q.half:q.zero;
    const active=cue&&same;
    counts.n++;counts.pilot+=+(q.fallback<0);counts.zero+=+(q.zero<0);
    counts.retry+=+act;counts.rescues+=+(retry<0&&q.zero>=0);counts.losses+=+(retry>=0&&q.zero<0);counts.wrong+=act?q.wrong:0;
    counts.full+=+((active?retry:q.fallback)<0);counts.initial+=+((active?q.zero:q.fallback)<0);
    counts.jointRetry+=+(active&&act);counts.jointRescue+=+(active&&retry<0&&q.zero>=0);counts.jointLoss+=+(active&&retry>=0&&q.zero<0);
  }
 }
 return {aligned,phase,transport,compute,motor,age,missing,...counts};
}
const out=[];
for(const aligned of [false,true])for(const [d,c,m] of [[0,0,0],[10,0,0],[10,5,5],[20,5,5]])for(const age of [80,40])for(const missing of ['none','anchor','follow']){
 const a=Array.from({length:5},(_,i)=>measure(aligned,i,d,c,m,age,missing));
 out.push(...a);
 if(missing==='none')console.log(aligned,d+c+m,age,...['cue','oldEligible','matched','added','follow','retry','rescues','losses','wrong','pilot','zero','initial','full','jointRetry','jointRescue'].map(k=>a.reduce((s,q)=>s+q[k],0)));
 if(missing!=='none')assert(a.every(x=>!x.retry));
}
fs.writeFileSync(process.argv[2],JSON.stringify(out),{flag:'wx'});
