'use strict';
const assert=require('node:assert/strict');
const d=require('./results/neutral.json'),p=require('./results/prior_socket.json');
const count=(rows,p)=>rows.filter(p).length;
for(const kind of ['normal','veto','absent','missingTail','missingBoth']){
 const rows=p.filter(x=>x.kind===kind);
 console.log(kind,'prior ones',count(rows,x=>x.info.saved),...['raw','window','accepted','force'].map(k=>count(rows,x=>x.info[k]!==x.info.saved)));
 for(const x of rows)assert.equal(x.info.accepted,x.info.saved);
}
for(const kind of ['match','late','single']){
 const rows=d.filter(x=>x.kind===kind);
 assert.equal(rows.length,48);
 for(const {cases:c} of rows){
   const b=c.full;
   if(b.issued){
     assert.equal(b.issued.flag,b.seen[1].first<-.10);
     assert.equal(b.issued.t,b.seen[1].t+7);
     assert.equal(b.events[1][1],1);
     if(b.issued.flag)for(const k of ['anchor','offset','drift','reverseDrift']){
       const q=c[k].issued;
       assert(q.current.t<q.t&&q.anchor.t<b.seen[0].t);
       assert.deepEqual(q.displacement,q.anchor.pos.map((v,i)=>v-q.current.pos[i]));
     }
   }
 }
 console.log(kind,'flags',count(rows,x=>x.cases.full.issued?.flag),'issued',count(rows,x=>x.cases.full.issued));
 for(const k of Object.keys(rows[0].cases)){
   const wrong=rows.map(x=>Math.abs(x.cases[k].final*1000));
   console.log(k,'negative',count(rows,x=>x.cases[k].final<0),'gains',count(rows,x=>x.cases[k].final<0&&x.cases.full.final>0),
   'losses',count(rows,x=>x.cases[k].final>0&&x.cases.full.final<0),'changed',count(rows,x=>x.cases[k].change>=0),
   'mean/max',wrong.reduce((s,n)=>s+n,0)/rows.length,Math.max(...wrong));
 }
}
const starts=d.filter(x=>x.kind==='match');
for(const mask of ['none','dropSecond','dropFirst','both']){
 const rows=starts.map(x=>x.cases.full.seen[0]);
 const admitted=count(rows,x=>!['dropFirst','both'].includes(mask)&&x.first<-.10||!['dropSecond','both'].includes(mask)&&x.second<-.10);
 console.log('first-peak replay',mask,admitted,rows.length);
}
for(const {cases:c} of starts)assert.equal(c.anchor.final,c.offset.final);
