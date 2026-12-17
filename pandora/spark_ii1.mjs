import {aligned} from '../volumes/spark_ii1.mjs';
import {field} from '../volumes/spark_ii.mjs';
import {createTwin} from '../docs/sphero/twin.mjs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';

const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const dist=(a,b)=>Math.hypot(...a.map((v,j)=>v-b[j]));
const old={fixedEye:true,noAnchor:true,noBody:true};
const arms={sparkII:old,full:{},fixedEye:{fixedEye:true},noAnchor:{noAnchor:true},noBody:{noBody:true},fixedNoise:{fixedNoise:true}};
function make(seed,open=false,noise=.0006){
  const start=open?[.5,.5]:seed%2?[.038,.038]:[.196,.154];
  const twin=createTwin({parameters:{width:open?1:.234,height:open?1:.192,
    velocityNoise:noise,motorTau:.18+.02*(seed%4)},seed,start});
  let roll=[0,0],obs=twin.observe();
  function read(k){
    const xy=twin.snapshot().robot.position;
    const pos=xy.map((x,j)=>x-start[j]);
    const v=obs.velocity.map((x,j)=>x+.0015*Math.sin(seed+2*j));
    const u=xy[0]*52+seed,w=xy[1]*68-seed;
    const light=(k<4?180:k<130?40:k<260?110:32)*Math.exp(.32*Math.sin(u)+.22*Math.cos(w));
    const z=1+.1*Math.sin(w)*Math.cos(u)+.008*Math.cos(k*11+seed);
    const p={t:k/10,light,velocity:v,ports:{velocity:v,applied_roll:roll,
      speed:[Math.hypot(...v)],accelerometer:[0,0,z]}};
    return {p,pos};
  }
  function apply(k,speed,heading){
    const shove=k%93===39;
    const surfaceAcceleration=shove?[1.1*Math.cos(seed+k),1.1*Math.sin(seed+k)]:[0,0];
    const drag=k%160>=62&&k%160<108;
    roll=[speed*Math.cos(heading),speed*Math.sin(heading)];
    const xy=twin.snapshot().robot.position;
    obs=twin.interval({speed,heading},{surfaceDrag:drag?7:0,surfaceAcceleration},20);
    const travel=dist(xy,twin.snapshot().robot.position);
    return {shove,travel,drag};
  }
  return {read,apply};
}
function mass(s){
  const sites=Object.values(s.inquiry.sites);
  return [0,1].flatMap(j=>[sites.reduce((a,c)=>a+c.count[j],0),sites.reduce((a,c)=>a+c.sum[j],0)]);
}
export function replay(board,packets){
  const results={},train=packets.slice(0,-96),future=packets.slice(-96);
  for(const [name,cut] of Object.entries(arms)){
    const b=aligned(board),ref=name==='sparkII'?field(board.inquiry):null;
    const rows=[],recent=[],delayed=[],last=new Map(),bank=new Map();
    const predictions=[];
    for(const {p,pos,shove} of train){
      const o={heading:0},q=b.step(p,o,cut);
      if(ref){
        const original=ref.step(p,o);
        for(const k of Object.keys(original))assert.deepEqual(original[k],q[k]);
      }
      const eye=cut.fixedEye?Math.tanh((p.light-packets[0].p.light)/board.inquiry.units[0]):q.eye;
      const key=q.xy.map(v=>Math.round(v/board.inquiry.spacing)).join(',');
      const n=board.inquiry.side;
      const slot=q.xy.map(v=>(Math.round(v/board.inquiry.spacing)%n+n)%n).join(',');
      if(bank.get(slot)===key&&p.t-last.get(key)>=10){
        delayed.push([(eye-q.prior[0])**2,(eye-mean(recent))**2]);
      }
      bank.set(slot,key);last.set(key,p.t);recent.push(eye);if(recent.length>16)recent.shift();
      rows.push({xy:q.xy,sat:Math.abs(eye)>.99,shift:Math.hypot(...q.shift)>0,
        out:q.external>.5,shove,drift:pos?dist(pos,q.xy):null});
    }
    const before=b.save(),moved=b.consolidate(),after=b.save();
    const displaced=aligned(board,before),relocated=displaced.consolidate(true);
    assert.equal(b.consolidate(),0);
    assert(dist(mass(before),mass(after))<1e-8);
    assert.deepEqual(before.inquiry.xy,after.inquiry.xy);
    // Compare both frozen maps on exactly the same subsequent sensory stream.
    const probes=[before,after,displaced.save()].map(s=>aligned(board,s));

    for(const {p:input} of future){
      const [x,y,z]=probes.map(b=>b.step(input,{heading:0},{...cut,freeze:true}));
      predictions.push([x.error,y.error,z.error]);
    }
    results[name]={frames:rows.length,saturated:rows.filter(r=>r.sat).length,
      shifts:rows.filter(r=>r.shift).length,external:rows.filter(r=>r.out).length,
      truePos:rows.filter(r=>r.out&&r.shove).length,shoves:rows.filter(r=>r.shove).length,
      drift:packets[0].pos?mean(rows.map(r=>r.drift)):null,
      span:[0,1].map(j=>{const a=rows.map(r=>r.xy[j]);return Math.max(...a)-Math.min(...a)}),
      consolidated:moved,relocated,delayed:delayed.length,lightLoss:delayed.length?[0,1].map(j=>mean(delayed.map(v=>v[j]))):null,
      future:[0,1,2].map(j=>mean(predictions.map(v=>v[j])))};
  }
  return results;
}
export function bench(board,seed,noise){
  const world=make(seed,false,noise),packets=[];
  let shove=false;
  for(let k=0;k<736;k++){
    packets.push({...world.read(k),shove});
    const angle=Math.floor(k/40)*Math.PI/2;
    ({shove}=world.apply(k,.052,angle));
  }
  return replay(board,packets);
}
export function restart(grow,board,state){
  const b=grow(board,structuredClone(state)),ids=b.dream('lifetime');
  const replay=grow(board,JSON.parse(JSON.stringify(b.save())));
  const test=make(17),rows=[];
  for(let k=0;k<10;k++){
    const {p}=test.read(k);p.t=state.time+.1*(k+1);
    const o=b.sense(p);assert.deepEqual(o,replay.sense(p));rows.push(o);
  }
  return {ids,hash:hash(rows),checkpoint:hash(b.save())};
}
export function live(grow,board,seed,mode,open,initial){
  const world=make(seed,open),b=grow(board,initial),rows=[],places=new Set();
  for(let k=0;k<256;k++){
    const {p,pos}=world.read(k),o=b.sense(p,arms[mode]);
    const motor=Math.min(255,Math.round(936*o.speed)),angle=Math.round(o.heading*180/Math.PI);
    if(o.actions.brake[0])assert.equal(motor,0);
    assert.deepEqual(o.actions.roll,[o.speed,o.heading]);
    const {travel,drag}=world.apply(k,motor/936,angle*Math.PI/180);
    places.add(pos.map(x=>Math.round(x/.016)).join(','));
    rows.push({stall:motor>0&&travel<.0004,motor,angle,travel,drag,
      drift:dist(o.inquiry.xy,pos),escaped:Math.hypot(...pos)>.045});
  }
  const state=b.save();
  return {mode,open,seed,hash:hash(rows),places:places.size,stalls:rows.filter(r=>r.stall).length,
    escaped:rows.some(r=>r.escaped),travel:rows.reduce((s,r)=>s+r.travel,0),
    dragError:mean(rows.filter(r=>r.drag).map(r=>Math.abs(r.travel*10-board.body.drive))),
    drift:mean(rows.map(r=>r.drift)),motor:mean(rows.map(r=>r.motor)),
    state:mode==='full'&&!open?state:undefined};
}
