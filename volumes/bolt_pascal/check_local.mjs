import {fits,makeSchooledReflex,save} from './local_port.mjs';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {simulate} from './curves.cjs';
const data=JSON.parse(fs.readFileSync(new URL('./results/local_live.json',import.meta.url)));
const count=f=>data.filter(f).length;
const report={n:data.length};
for(const k of ['base','reflex','local']){
 const mean=f=>data.reduce((s,r)=>s+f(r[k]),0)/data.length;
 report[k]={correct:count(r=>r[k].retreat),loss:count(r=>r.base.retreat&&!r[k].retreat),rescued:count(r=>!r.base.retreat&&r[k].retreat),
   wrong:mean(q=>q.wrong)*data.length,path:mean(q=>q.path),energy:mean(q=>q.energy),retreatMM:-1000*mean(q=>q.final)};
}
report.accepted=count(r=>r.local.slots[1].accepted);
report.slower=count(r=>r.local.slots[1].slower);
report.acceptedNoSlow=count(r=>r.local.slots[1].accepted&&!r.local.slots[1].slower);
report.second=count(r=>r.local.slots[1].b);
report.disconnectedDiff=count(r=>r.local.slots.some(s=>s.disconnected.action!==s.votes[0].action));
report.lostVsReflex=count(r=>r.reflex.retreat&&!r.local.retreat);
report.gainedVsReflex=count(r=>!r.reflex.retreat&&r.local.retreat);
report.sensitivity=[.5,1,2].map(scale=>({scale,immediate:count(r=>makeSchooledReflex(fits[0].part)(r.local.slots[0].stimulus*scale,0,false).action)}));
for(const r of data){
 const [a,b]=r.local.slots;
 assert.equal(Math.abs(a.b),Math.abs(a.v)>=8?100:0);
 assert.equal(b.b,0);
 assert.equal(b.accepted,a.b!==0);
 assert.equal(b.slower,Math.abs(b.v)<Math.abs(a.v));
}
for(const r of [data.find(r=>r.reflex.retreat&&!r.local.retreat),data.find(r=>r.local.slots[0].b),data.find(r=>!r.local.slots[0].b)].filter(Boolean)){
 const q=simulate(r.opts,r.local.slots[0].b?3:0);
 assert.equal(q.final,r.local.final);
 assert.equal(q.wrong,r.local.wrong);
 assert.equal(q.path,r.local.path);
}
const first=data.find(r=>r.reflex.retreat&&!r.local.retreat)??data.find(r=>!r.local.slots[0].b);
report.example={opts:first.opts,v:first.local.slots[0].v,wheels:first.reflex.wheels[0],local:first.local.slots[0].b,final:[first.local.final,first.reflex.final]};
console.log(report);
save(process.argv[2],report);
