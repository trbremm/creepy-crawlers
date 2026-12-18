import {create} from '../volumes/bolt-value.mjs';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const {board,experience,traces}=JSON.parse(readFileSync(0,'utf8'));
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const make=(cut={},saved)=>create(board,experience,saved,cut);
function synthetic(brake,side=0){
  return Array.from({length:45},(_,i)=>({
    t:i*.1,velocity:[(i===9||i===10) ? .35 : 0,0],
    accelerometer:{x:i===11?side:0,y:i===9?-.35:i===11?brake:0,z:1},
    attitude:{pitch:0,roll:0}
  }));
}
function run(rows,cut={}){
  const c=make(cut);
  return rows.map(s=>c.step(s).mind);
}
function compare(rows){
  const live=run(rows),gain=mean(live.map(r=>r.impulse.gain));
  const controls={live,off:run(rows,{off:true}),matched:run(rows,{constant:gain}),
                  fixed:run(rows,{fixed:true}),unplug:run(rows,{unplug:true})};
  const metrics={};
  for(const [key,out] of Object.entries(controls)){
    const asks=out.flatMap((r,i)=>r.action==='ask'?[i]:[]);
    metrics[key]={asks:asks.length,next:asks[1]??null,changed:out.filter((r,i)=>r.action!==live[i].action).length};
  }
  return {gain,metrics};
}
const pulse=synthetic(.85),organ=make();
pulse.slice(0,11).forEach(s=>organ.step(s));
const checkpoint=JSON.parse(JSON.stringify(organ.save())),restored=make({},checkpoint);
for(const s of pulse.slice(11))assert.deepEqual(restored.step(s),organ.step(s));
const off=run(pulse,{off:true}),actual=run(pulse);
assert.ok(actual[11].impulse.axial<0&&actual[9].impulse.axial>0);
assert.ok(actual[11].impulse.gain>1);
assert.ok(off.every(r=>r.impulse.gain===1));
assert.notEqual(actual[11].impulse.axial,off[11].impulse.axial);
const gap=make();
for(const s of pulse.slice(0,10))gap.step(s);
assert.equal(gap.step(pulse[20]).mind.impulse.axial,0);
const tilt=make();
for(const sample of pulse){
  const b=.26,p=-.33;
  const still={...sample,attitude:{pitch:p*180/Math.PI,roll:b*180/Math.PI},
    accelerometer:{x:Math.sin(b)*Math.cos(p),y:-Math.sin(p),z:Math.cos(b)*Math.cos(p)}};
  assert.ok(Math.abs(tilt.step(still).mind.impulse.axial)<1e-10);
}
// Equal peak, longer exposure. A single-sample detector cannot differ.
const one=synthetic(0),two=synthetic(0);
two[10].accelerometer.y=two[9].accelerometer.y;
assert.ok(run(two)[10].impulse.axial>run(one)[10].impulse.axial);
const mirror=run(synthetic(.35,.8)),swap=run(synthetic(.35,-.8));
assert.ok(Math.abs(mirror[11].impulse.lateral+swap[11].impulse.lateral)<1e-10);
const results={};
// At the first quiet opportunity, match mean gain over the prefix only.
// The evaluator may replay this prefix, the tissue never sees the future.
const sweep={live:[],matched:[],off:[],fixed:[],mean:[]};
for(let n=0;n<=100;n++){
  const rows=synthetic(n/100).slice(0,14);
  const live=run(rows);
  const gain=mean(live.map(r=>r.impulse.gain));
  for(const [key,cut] of Object.entries({live:{},matched:{constant:gain},off:{off:true},
                                         fixed:{fixed:true},mean:{mean:true}})){
    const r=key==='live'?live:run(rows,cut);
    if(r.at(-1).action==='ask')sweep[key].push(n);
  }
}
assert.ok(sweep.live.length&&sweep.live.length<101);
console.error('First recheck by braking amplitude in hundredths of g',
  Object.fromEntries(Object.entries(sweep).map(([k,a])=>[k,[a[0],a.length]])));
// Repeated conditioning gives the learned gains an opportunity to diverge.
// The final probe is the same. Compare predictions from a restored prefix.
for(const history of ['idle','repeated']){
  const prefix=Array.from({length:40},(_,i)=>({
    t:i/10,velocity:[.2,0],attitude:{pitch:0,roll:0},
    accelerometer:{x:0,y:history==='repeated'&&i<30 ? (i%2 ? .2 : -.2) : 0,z:1}
  }));
  const counts={};
  for(const [name,cut] of Object.entries({live:{},fixed:{fixed:true},off:{off:true}})){
    const base=make(cut);
    for(const s of prefix)base.step(s);
    const saved=base.save();
    counts[name]=0;
    for(let n=0;n<=100;n++){
      const organ=make(cut,saved);
      const rows=synthetic(n/100).slice(4,14);
      const last=rows.map(s=>organ.step({...s,t:s.t+3.6})).at(-1);
      if(last.mind.action==='ask')counts[name]++;
    }
  }
  console.error(history,counts);
}
for(const [k,s] of Object.entries({coast:synthetic(0),brake:synthetic(.35),reverse:pulse,side:synthetic(0,.8),...traces}))
  results[k]=compare(s);
assert.equal(results.coast.metrics.live.asks,1);
assert.equal(results.side.metrics.live.asks,1);
assert.equal(results.brake.metrics.live.asks,1);
assert.equal(results.reverse.metrics.live.next,13);
assert.equal(results.reverse.metrics.unplug.next,null);
console.log(JSON.stringify(results));
