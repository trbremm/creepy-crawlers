/** Matched physical catches in the feeding page, based on effort_observation.mjs. */
import assert from 'node:assert/strict';
import {readFileSync, writeFileSync} from 'node:fs';
import loadMujoco from '../../../docs/tentacle/mujoco.js';
import * as Spatial from '../../../docs/tentacle/spatial.mjs';
import {makeArmSense, makePair, verifyPair, placeTestBall} from '../../../docs/tentacle/self-sense.mjs';

import * as grip from '../../../docs/tentacle/moving-grip.mjs';
import {receivePressure} from '../../../docs/tentacle/pressure-join.mjs';
const gripSense={...grip};
const original=(pressure,site,peak)=>pressure[site+1] && pressure[site+1]>=.2*pressure[site]?site+1:peak;

const transfer=process.argv.includes('--transfer');
const assets=new URL('../../../docs/tentacle/',import.meta.url);
const read=name=>readFileSync(new URL(name,assets),'utf8');
const page=read('index.html');
const extract=(start,end)=>{
  const a=page.indexOf(start), b=page.indexOf(end,a);
  assert(a>=0 && b>a);
  return page.slice(a,b);
};
const source=extract('var CELL_NIN','\nconst $ = id =>')
  .replace('A.readSelf?.(A, d);','A.readSelf?.(A, d); opts.record(A, segBall[A.i]);');
const {makeHoles,makeFeel,CELL_STRETCH}=new Function(`
  ${source}
  ${extract('const SQUISH_ATTR =',';')};
  function squishXml(xml) {
    return xml.replace(/<geom name="([A-H]?g\\d+)"/g, '<geom name="$1" ' + SQUISH_ATTR);
  }
  return {makeHoles,makeFeel,CELL_STRETCH};
`)();
const mj=await loadMujoco();
const json=file=>JSON.parse(read(file));
const body=json('tent.json'), feel=makeFeel(mj,json('feel.json'));
const model=verifyPair(json('change-pair.json'));
const contactPart=json('contact-reflex.json').part, twistPart=json('twist-part.json');
// Preserve the pre-transfer controls for matched lab comparisons only.
function previousArmSense(model, mode) {
  const states = new Map(), fatigue=makePair(model);
  let clock=0, relief=0;
  return (arm, data) => {
    let effort=0;
    for (const [k, section] of arm.capsuleShear.entries()) {
      if (!section) continue;
      if (!states.has(k)) states.set(k, {
        drive:makePair(model), motion:makePair(model), strain:makePair(model), x:0, y:0
      });
      const s=states.get(k);
      const magnitude=Math.hypot(s.x,s.y);
      const speed=(s.x*data.qvel[arm.dof[k]] + s.y*data.qvel[arm.depth.dof[k]]) /
        Math.max(.01,magnitude);
      const drive=s.drive(Math.tanh(2*magnitude));
      const motion=s.motion(Math.tanh(speed/4));
      const strain=s.strain(Math.tanh(Math.hypot(...section.strain)/.1));
      const gap=Math.max(0,drive.short - Math.max(0,motion.short));
      effort=Math.max(effort, gap*Math.max(0,strain.long));
      const response=Math.min(.65, 3*gap*Math.max(0,strain.change));
      const scale=mode==='yield' ? 1-response : 1;
      const adjust=(p,n)=>{
        const difference=data.ctrl[p]-data.ctrl[n];
        if (scale<1) {
          const offset=.5*(1-scale)*difference;
          data.ctrl[p]-=offset;
          data.ctrl[n]+=offset;
        }
        return difference;
      };
      s.x=adjust(arm.R[k],arm.Lm[k]);
      s.y=adjust(arm.depth.pos[k],arm.depth.neg[k]);
      section.sense={drive,motion,strain,response};
    }
    if (++clock===5) {
      clock=0;
      relief=Math.min(1, Math.max(0, 2.5*fatigue(Math.tanh(3*effort)).long));
    }
    arm.relief=relief;
    if (mode==='loosen') for (let k=0;k<arm.S.length;k++) {
      data.ctrl[arm.S[k]]*=1-relief;
      arm.suck[k]=data.ctrl[arm.S[k]];
    }
  };
}

function trial(segment,degrees,mode,constant=0) {
  const moving=['transfer','noTravel','constant'].includes(mode);
  function reader() {
    const step=moving?makeArmSense(model):previousArmSense(model,mode);
    return (arm,d)=>{
      if(mode==='noTravel') {
        // Destroy only the sense of travel in the experimental readout.
        for(const axis of Object.values(arm.muscleFeedback))
          for(const joint of axis) joint.velocity=0;
      }
      step(arm,d);
      if(mode==='constant') {
        arm.relief=constant;
        gripSense.shareGrip(arm,d);
      }
    };
  }
  const history=[];
  let maxRelief=0, prey=-1, touches=0, energy=0, peak=0, impulse=0, tick=0;
  const trace=[];
  const world=makeHoles(mj,body,16,{
    armSpec:[{x:-.75,z:2.2,brain:'cell'}], mouth:far?[.35,.924]:[0,1.33],
    spatial:Spatial, water:true, selfSolid:true, shapes:true,
    cell:{p:Float64Array.from(CELL_STRETCH.p),v:CELL_STRETCH.v},
    feel, touch:'wrap', skin:.025, tipGrip:40, capsuleShear:true,
    twist:'active', twistPart, contactPart, contactFilter:true, reachR:1.6,
    gripSense:moving?gripSense:null,
    makeArmSense:mode==='off'?null:reader,
    record(arm,contacts) {
      if(prey<0) return;
      maxRelief=Math.max(maxRelief,arm.relief??0);
      if(!tick) assert(contacts.includes(prey));
      const sections=arm.capsuleShear.filter(Boolean);
      const strain=sections.reduce((sum,s)=>sum+Math.hypot(...s.strain)**2,0);
      const reaction=Math.max(...sections.map(s=>s.sense?.response??0));
      history.push([tick,arm.relief??0,strain,contacts.includes(prey),arm.gripMap?.site,arm.gripMap?.next,arm.transfers||0]);
      if(tick<30) {
        energy+=strain*.02;
        touches+=Number(contacts.includes(prey));
        impulse+=reaction;
        peak=Math.max(peak,reaction);
        trace.push([strain,reaction,contacts.includes(prey)]);
      }
    }
  });
  try {
    prey=placeTestBall(world,segment,degrees);
    assert(prey>=0);
    for(;tick<325;tick++){
      world.step();
      if(world.eaten||world.slipped||world.dropped||!world.ball[prey].on) break;
    }
    assert(trace.length && Number.isFinite(energy));
    return {transfers:world.arms[0].transfers||0,segment,degrees,mode,history,maxRelief,slipped:world.slipped??0,dropped:world.dropped,energy,touches,peak,impulse,tick,delivered:world.eaten,trace};
  } finally {world.free();}
}

const far=process.argv.includes("--far");
const loosen=process.argv.includes("--loosen"), pilot=process.argv.includes("--pilot");
const fresh=process.argv.includes("--fresh");
const reserved=process.argv.includes('--reserved');
const controls=process.argv.includes('--controls');
const regression=process.argv.includes('--phase');
const reference=regression?JSON.parse(readFileSync(new URL(
  '../../results/tentacle_transfer'+(far?'_far':'')+(reserved?'_reserved':'_fresh')+'.json',import.meta.url),'utf8')):null;
if(regression) assert((fresh!==reserved) && !pilot && !controls);
const direction=process.argv.includes('--direction');
const cases=[];
if(process.argv.includes('--swap-tick')) {
  assert(far);
  const runs=[];
  for(const base of ['original','forward']) for(const change of [false,true]) {
    const readers=base==='original'?[original,receivePressure]:[receivePressure,original];
    const samples=[];
    let tick=-1;
    gripSense.movingGrip=(arm,skin,spacing)=>{
      tick++;
      grip.movingGrip(arm,skin,spacing,(p,site,peak)=>{
        const picks=readers.map(fn=>fn(p,site,peak));
        if(tick===10 || picks[0]!==picks[1])
          samples.push({tick,site,peak,here:p[site],neighbour:p[site+1],picks});
        return picks[Number(change && tick===10)];
      });
    };
    const result=trial(10,198.75,'transfer');
    runs.push({base,change,samples,result});
    console.log(base,change,result.delivered,result.tick,samples.slice(0,2));
  }
  writeFileSync(new URL('../../results/pressure_join_swap.json',import.meta.url),JSON.stringify(runs)+'\n');
} else if(direction) {
  const unseen=process.argv.includes('--unseen');
  const angles=unseen?[18.75,108.75,198.75,288.75]:reserved?[11.25,101.25,191.25,281.25]:[22.5,112.5,202.5,292.5];
  const modes=unseen?['forward','original','reverse','single']:['forward'];
  const saved=unseen?null:JSON.parse(readFileSync(new URL('../../results/tentacle_transfer'+(far?'_far':'')+(reserved?'_reserved':'_fresh')+'.json',import.meta.url)));
  const selectors={original,reverse:(p,s,k)=>receivePressure(p,s,k,-1),single:(p,s,k)=>receivePressure(p,s,k,0)};
  for(const segment of [8,9,10]) for(const degrees of angles) {
    const row={segment,degrees};
    for(const mode of modes) {
      gripSense.movingGrip=(arm,skin,spacing)=>grip.movingGrip(arm,skin,spacing,selectors[mode]);
      row[mode]=trial(segment,degrees,'transfer');
    }
    if(saved){
      const ref=saved[cases.length].active;
      assert.equal(degrees,ref.degrees);
      assert.equal(segment,ref.segment);
      row.same=JSON.stringify(row.forward.history)===JSON.stringify(ref.history);
    }
    cases.push(row);
    console.log(segment,degrees,...modes.map(m=>[row[m].delivered,row[m].transfers,row[m].tick]),row.same);
  }
  const suffix=(far?'_far':'_near')+(unseen?'_unseen':reserved?'_reserved':'_development');
  writeFileSync(new URL('../../results/pressure_join'+suffix+'.json',import.meta.url),JSON.stringify(cases)+'\n');
} else {
if(regression) gripSense.movingGrip=(arm,skin,spacing)=>grip.movingGrip(arm,skin,spacing,original);

for(const segment of [8,9,10]) for(const degrees of (reserved?[11.25,101.25,191.25,281.25]:fresh?[22.5,112.5,202.5,292.5]:[0,45,90,135,180,225,270,315])){
  if(pilot && ![0,90].includes(degrees)) continue;
  if(regression) {
    const r=trial(segment,degrees,'transfer');
    const expected=reference[cases.length].active;
    for(const field of ['segment','degrees','tick','delivered','slipped','dropped','transfers','history'])
      assert.deepEqual(r[field],expected[field],segment+' / '+degrees+' / '+field);
    cases.push({segment,degrees,frames:r.history.length,transfers:r.transfers,delivered:r.delivered});
    continue;
  }
  if(controls) {
    const active=trial(segment,degrees,'transfer');
    const constant=active.history.reduce((s,t)=>s+t[1],0)/active.history.length;
    const flat=trial(segment,degrees,'constant',constant);
    const noTravel=trial(segment,degrees,'noTravel');
    cases.push({active,flat,noTravel});
    console.log(segment,degrees,...[active,flat,noTravel].map(r=>[r.delivered,r.transfers,r.tick]));
    continue;
  }
  const base=trial(segment,degrees,transfer?'loosen':'off');
  const active=trial(segment,degrees,transfer?'transfer':loosen?'loosen':'yield');
  if(!transfer && !pilot && degrees===0) {
    const observer=trial(segment,degrees,'watch');
    assert.deepEqual(observer.trace.map(t=>[t[0],t[2]]),base.trace.map(t=>[t[0],t[2]]));
    assert.equal(observer.tick,base.tick);
    assert.equal(observer.delivered,base.delivered);
  }
  cases.push({base,active});
  console.log(segment,degrees,(active.energy/base.energy).toFixed(3),base.touches,active.touches,base.delivered,active.delivered,active.peak.toFixed(3),active.maxRelief.toFixed(3),active.tick,active.slipped,active.transfers);
}
if(regression) {
  assert.equal(cases.length,reference.length);
  console.log(far?'far':'near',reserved?'reserved':'fresh',cases.length,
    'matched histories, frames',cases.reduce((s,r)=>s+r.frames,0));
} else {
  const label=(controls?'controls':transfer?'transfer':loosen?'loosen':'yield')+(far?'_far':'')+(pilot?'_pilot':'')+(reserved?'_reserved':fresh?'_fresh':'');
  writeFileSync(new URL('../../results/tentacle_'+label+'.json',import.meta.url),JSON.stringify(cases)+'\n');
}
}
