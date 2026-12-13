'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const data=require('./results/bandwidth.json'),{cut}=require('./results/observable_exam.json');
assert.equal(data.length,480);
for(const q of data){
 const {plans,edits}=q.retry,[a,b]=plans;
 const s=Math.sign(a.cmd);
 assert.equal(a.execute-a.capture,q.delay);
 assert.equal(b.execute-a.execute,100);
 assert.equal(b.cmd,b.v*s<0&&s*b.acc[0]<=cut?s*50:0);
 assert.deepEqual(q.held.wheels,Array(5).fill(q.one.wheels[0]));
 assert.deepEqual(q.one.edits,edits.slice(0,5));
 assert.equal(edits.filter(x=>x.slot===2).length,5);
 assert(q.zero.wheels.every(x=>x.every(v=>v===0)));
 assert(q.retry.wheels.every(x=>x.every(v=>v===b.cmd)));
 q.active=!!b.cmd;
 q.wrong=edits.filter(x=>x.slot===2&&x.wrong).length;
 q.retryOtherwiseSteer=q.active?q.retry:q.one;
 q.retryOtherwiseHold=q.active?q.retry:q.held;
}
const end=(r,k)=>k==='ordinary'?r.ordinary:r[k].final;
const count=(a,f)=>a.reduce((z,r)=>z+Number(f(r)),0);
function compare(a,k,c){
 const change=r=>1000*(end(r,c)-end(r,k));
 const win=r=>end(r,c)>=0&&end(r,k)<0,loss=r=>end(r,c)<0&&end(r,k)>=0;
 const worlds=f=>[...new Set(a.filter(f).map(r=>r.world))];
 return {ok:count(a,r=>end(r,k)<0),save:count(a,win),lose:count(a,loss),
  mean:count(a,change)/a.length,winners:worlds(win),losers:worlds(loss)};
}
function stats(a){
 const r={n:a.length,tries:count(a,q=>q.active),wrong:count(a,q=>q.wrong)};
 for(const k of ['ordinary','one','held','zero','retry','retryOtherwiseSteer','retryOtherwiseHold'])r[k]=compare(a,k,'ordinary');
 for(const k of ['held','zero','retry','retryOtherwiseSteer'])r[k+'VsLive']=compare(a,k,'one');
 r.retryVsHeld=compare(a,'retry','held');
 r.activeVsHeld=compare(a,'retryOtherwiseHold','held');
 r.retryVsZero=compare(a,'retry','zero');
 return r;
}
const groups={all:stats(data)};
for(const drop of [false,true])for(const delay of [0,40,100]){
 const a=data.filter(q=>q.drop===drop&&q.delay===delay);
 const t=groups[(drop?'drop':'sent')+delay]=stats(a);
 console.log(drop,delay,t.tries,t.wrong,...['ordinary','one','held','zero','retry','heldVsLive','retryVsLive','retryVsHeld','retryOtherwiseSteerVsLive','activeVsHeld'].map(k=>[t[k].ok,t[k].save,t[k].lose,t[k].mean.toFixed(2)].join('/')));
}
for(const t of [0,154,157])groups['push'+t]=stats(data.filter(q=>q.t===t));
console.log(JSON.stringify(groups.all));
fs.writeFileSync(process.argv[2],JSON.stringify(groups,null,2),{flag:'wx'});
