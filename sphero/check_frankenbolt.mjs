import '../docs/frankenbolt/parts.js';
import '../docs/frankenbolt/live.js';
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
const {World,Ring,Lamp}=globalThis.Franken;
const bank=JSON.parse(readFileSync('docs/volume/genome-bank.js','utf8').split('const bank = ')[1].trim().slice(0,-1));
for(const n of [4,6,8]){
  const ring=new Ring();
  ring.splice(n);
  const p=bank.find(c=>c.cells===n&&c.sign<0).program;
  const normalized=p.steps.map(([d,op,args])=>[d,op,args.map(([s,k,v])=>[s,k,typeof v==='boolean' ? v : v==='1/2' ? .5 : Number(v)])]);
  assert.deepEqual([...ring.steps].sort((a,b)=>a[0]-b[0]),normalized.sort((a,b)=>a[0]-b[0]));
}
const forks=[];
for(const [a,b] of [[4,6],[6,4]]){
  for(const sign of [-1,1,0]){
    for(let i=0;i<a;i++){
      const r=new Ring();
      r.splice(a);r.advance();
      r.body.forEach((c,j)=>c.v=i===j?sign:0);
      const carrier=r.body[i], before=r.packet(), changed=r.splice(b);
      if(!changed){
        assert(sign && ['E','F'].includes(carrier.id));
        assert.deepEqual(r.packet(),before);
        continue;
      }
      if(sign) assert(r.body.includes(carrier) && carrier.v===sign);
      else assert.equal(r.packet(),null);
      const inherited=r.packet(), fires=[];
      for(let j=1;j<=2*b;j++) if(r.advance())fires.push(j);
      assert.deepEqual(fires,sign?[2*b-inherited.phase]:[]);
      forks.push({a,b,before,inherited,fires});
    }
  }
}
function replay(mode,program,length=133){
  const w=new World(mode), records=[];
  const id=w.brain.ring, body=w.twin;
  for(let i=0;i<length;i++){
    const r=w.tick(program(i));
    assert.equal(w.brain.ring,id);
    assert.equal(w.twin,body);
    assert.equal(id.body.reduce((s,c)=>s+Math.abs(c.v),0),1);
    if(r.edit && mode!=='reset'){
      assert.equal(r.edit.before.id,r.edit.after.id);
      assert.equal(r.edit.before.v,r.edit.after.v);
    }
    records.push(r);
  }
  return records;
}
const times=(rows,f)=>rows.filter(f).map(r=>r.t);
const trials={};
for(const mode of ['live','fixed','muted','raw','reset']){
  const lamp=new Lamp();
  const rows=trials[mode]=replay(mode,t=>lamp.sample(t));
  console.log(mode,JSON.stringify({
    hits:times(rows,r=>r.beat&&r.pred).length,
    misses:times(rows,r=>r.beat&&!r.pred),
    false:times(rows,r=>!r.beat&&r.pred),
    moves:times(rows,r=>r.drive),edits:times(rows,r=>r.edit),holds:times(rows,r=>r.hold)}));
}
const {live,fixed,muted,raw,reset}=trials;
// Is the surprise gate necessary for these exact inputs? Force it open.
const forced=new World('muted'), beacon=new Lamp();
for(const expected of live){
  forced.brain.error=true;
  assert.deepEqual(forced.tick(beacon.sample(expected.t)),expected);
}
console.log('Always-open gate also matches all 133 ticks');
const reuse=new Ring();
reuse.splice(6);
const pair=reuse.body.slice(2,4);
reuse.splice(4);
reuse.splice(6);
assert(pair.every((c,i)=>c===reuse.body[i+2]));
assert.deepEqual(times(live,r=>r.edit),[49,101]);
assert.deepEqual(times(live,r=>r.surprise),[32,36,40,92,96,100]);
assert.deepEqual(times(live,r=>r.hold),[102,103]);
assert.deepEqual(fixed,muted);
assert(live[56].x!==fixed[56].x && live[55].x===fixed[55].x);
assert(raw[106].drive && !live[106].drive);
assert(reset[61].pred && !live[61].pred);
const omitted=replay('live',t=>t%8===0 && t!==32);
assert.deepEqual(times(omitted,r=>r.surprise),[32]);
assert(!omitted.some(r=>r.edit));
const extra=replay('live',t=>t<16?t%8===0:t<80?(t-16)%16===0:(t-80)%8===0,145);
assert.deepEqual(times(extra,r=>r.edit),[49,97]);
const again=replay('live',t=>t<24?t%8===0:t<84?(t-24)%12===0:t<132?(t-84)%8===0:(t-132)%12===0,182);
assert.deepEqual(times(again,r=>r.edit),[49,101,157]);
console.log(forks.length,'transfers, omission, 16 and regrowth passed');
if(process.argv[2]) writeFileSync(process.argv[2],JSON.stringify({trials,omitted,extra,again,forks}),{flag:'wx'});
