import '../docs/frankenbolt/parts.js';
import '../docs/frankenbolt/live.js';
import assert from 'node:assert/strict';
import fs from 'node:fs';
const {World,Ring,Lamp}=globalThis.Franken;
const out={};
for(const mode of ['forward','fold','bend','orient','position']){
  const rows=[],forks=[];
  for(const a of [8,12,16])for(const b of [8,12,16]){
    if(a!==b){
      const w=new World(mode);
      w.brain.ring.splice(a/2);
      const run=[];
      for(let i=0;i<=3*a+5*b;i++)run.push(w.tick(i<=3*a?i%a===0:(i-3*a)%b===0));
      const {edit,t}=run.find(r=>r.edit);
      assert(!run.some(r=>r.hold));
      assert.equal(edit.before.id,edit.after.id);
      assert.equal(edit.before.v,edit.after.v);
      rows.push({a,b,edit,ok:run.slice(t+1).every(r=>!r.surprise)});
    }
    for(let i=0;i<a/2;i++)for(const sign of [1,-1]){
      const r=new Ring();
      r.splice(a/2);r.advance();
      const carrier=r.body[i],anchor=r.body[0],predecessor=r.body.at(-1);
      r.body.forEach((c,j)=>c.v=j===i?sign:0);
      const changed=r.fold(b/2,mode!=='forward',['bend','position'].includes(mode),['orient','position'].includes(mode));
      if(!changed){forks.push({a,b,i,sign,blocked:true});continue}
      assert.equal(r.body[0],mode==='position' && i===0 ? predecessor : anchor);
      assert(r.body.includes(carrier)&&carrier.v===sign);
      assert.equal(new Set(r.body.map(c=>[c.x,c.y].join(','))).size,b/2);
      const hits=[];
      for(let j=1;j<=b*2;j++){
        if(r.advance())hits.push(j);
        assert.equal(r.body.reduce((s,c)=>s+Math.abs(c.v),0),1);
      }
      assert.equal(hits[1]-hits[0],b);
      const ok=hits[0]===b-1;
      if(mode==='position')assert.deepEqual(hits,[b-1,2*b-1]);
      forks.push({a,b,i,sign,hits,ok,join:r.join});
    }
  }
  out[mode]={rows,forks};
  if(mode==='position')assert.equal(forks.filter(r=>r.ok).length,108);
  console.log(mode,rows.filter(r=>r.ok).length,'/6',forks.filter(r=>r.ok).length,'/108');
}
const w=new World('position'),lamp=new Lamp();
const saved=JSON.parse(fs.readFileSync('sphero/results/frankenbolt.json')).trials.live;
out.live=saved.map(s=>{
  const r=w.tick(lamp.sample(s.t));
  assert.equal(r.drive,s.drive);
  assert.equal(r.x,s.x);
  assert(!r.hold);
  return r;
});
for(const r of out.position.rows)console.log(r.a,r.b,r.ok,r.edit.join);
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(out),{flag:'wx'});
