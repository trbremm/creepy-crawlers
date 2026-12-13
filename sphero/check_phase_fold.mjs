import '../docs/frankenbolt/parts.js';
import '../docs/frankenbolt/live.js';
import assert from 'node:assert/strict';
import fs from 'node:fs';
const {World,Lamp,Ring}=globalThis.Franken;
const out={runs:{},forks:[],transitions:[]};
for(const mode of ['live','raw','forward','fold']){
  const w=new World(mode),lamp=new Lamp(),rows=[];
  for(let t=0;t<=132;t++){
    const row=w.tick(lamp.sample(t));
    if(mode!=='live')assert(!row.hold);
    rows.push(row);
  }
  out.runs[mode]=rows;
  console.log(mode,rows.filter(r=>r.beat&&r.pred).length,rows.filter(r=>!r.beat&&r.pred).length,
    rows.filter(r=>r.edit).map(r=>[r.t,r.edit.join,r.packet.id]));
}
const {live,raw,forward,fold}=out.runs;
assert.deepEqual(fold.map(r=>[r.drive,r.x]),live.map(r=>[r.drive,r.x]));
assert.deepEqual(forward.map(r=>r.pred),raw.map(r=>r.pred));
assert.equal(fold[101].edit.join.path,'ADCB');
assert.equal(fold[101].edit.join.seam,'B→A');
for(const m of [4,6,8])for(const n of [4,6,8])if(m!==n){
  for(const sign of [-1,1])for(let i=0;i<m;i++)for(const reverse of [false,true]){
    const r=new Ring();
    r.splice(m);r.advance();
    const A=r.body[0], carrier=r.body[i];
    for(const c of r.body)c.v=c===carrier?sign:0;
    if(!r.fold(n,reverse)){assert.equal(r.body[i],carrier);out.forks.push({m,n,sign,i,reverse,ok:false,blocked:true});continue;}
    assert.equal(r.body[0],A);
    assert(r.body.includes(carrier)&&carrier.v===sign);
    assert.equal(new Set(r.body.map(c=>[c.x,c.y].join(','))).size,n);
    const inherited=r.packet(),hits=[];
    for(let j=1;j<=2*n;j++)if(r.advance())hits.push(j);
    assert.deepEqual(hits,[2*n-inherited.phase]);
    out.forks.push({m,n,sign,i,reverse,inherited,hits,ok:hits[0]===2*n-1,join:r.join});
  }
}
for(const reverse of [false,true]){
  const rows=out.forks.filter(r=>r.reverse===reverse);
  console.log('reversal allowed',reverse,'on time',rows.filter(r=>r.ok).length,'/',rows.length);
}
for(const a of [8,12,16])for(const b of [8,12,16])if(a!==b){
  const w=new World('fold');
  w.brain.ring.splice(a/2);
  const rows=[];
  for(let t=0;t<=3*a+5*b;t++)rows.push(w.tick(t<=3*a?t%a===0:(t-3*a)%b===0));
  const edit=rows.find(r=>r.edit);
  const after=rows.filter(r=>r.t>edit.t);
  const trial={a,b,edit:edit.edit,ok:after.every(r=>!r.surprise),first:after.find(r=>r.pred).t-edit.t};
  out.transitions.push(trial);
  console.log(a,b,trial.ok,trial.first,edit.packet,edit.edit.join.path);
}
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(out),{flag:'wx'});
