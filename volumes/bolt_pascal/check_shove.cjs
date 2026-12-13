'use strict';
const {cut,records}=require('./results/shove.json'),assert=require('node:assert/strict'),fs=require('node:fs');
const summary=[];
for(const i of [0,1,2]){
 const matched=records.filter(r=>r.drop[i].v===r.lost[i].v);
 console.log('matched',i,matched.length);
 for(const fault of ['drop','lost']){
  const a=records.map(r=>r[fault][i]);
  const n=f=>a.filter(f).length;
  const picked=x=>x.retry?x.half:x.zero;
  for(const q of a){
    assert.equal(q.read,q.packets.at(-1).acc[0]*Math.sign(q.cmd));
    assert.equal(q.retry,q.read<=cut);
    assert.equal(q.v,q.packets.at(-1).loc-q.packets[0].loc);
  }
  const s={width:a[0].width,fault,matched:matched.length,n:a.length,correct:n(x=>x.retry===(fault==='drop')),
   retry:n(x=>x.retry),zero:n(x=>x.zero<0),half:n(x=>x.half<0),selected:n(x=>picked(x)<0),
   rescued:n(x=>x.zero>=0&&picked(x)<0),lost:n(x=>x.zero<0&&picked(x)>=0),
   missed:n(x=>!x.retry&&x.zero>=0&&x.half<0),wouldLose:n(x=>x.zero<0&&x.half>=0),
   wrong:a.reduce((z,x)=>z+(x.retry?x.wrong:0),0),allWrong:a.reduce((z,x)=>z+x.wrong,0),
   matchedCorrect:matched.filter(r=>r[fault][i].retry===(fault==='drop')).length};
  console.log(s);
  summary.push(s);
 }
}
for(const r of records)for(const f of ['drop','lost']){
 const [a,b,c]=r[f];
 assert.equal(a.v,b.v);
 assert.deepEqual(a.packets.slice(0,5),b.packets.slice(0,5));
}
fs.writeFileSync(process.argv[2],JSON.stringify(summary),{flag:'wx'});
