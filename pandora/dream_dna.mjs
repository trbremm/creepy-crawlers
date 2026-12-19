// Independent tissue forks. The volume receives only Dreamscape packets.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {roll} from './dreamscape.mjs';
import {landscape} from './dreamscape_school.mjs';

const hash=v=>createHash('sha256').update(JSON.stringify(v)).digest('hex');
export function round(grow,{boards,seed,dna,priors,exam=false}){
  assert.equal(Object.keys(boards).length,1);
  const [[id,b]]=Object.entries(boards);
  const {mask,offset,gripOffset,position,challenge}=dna;
  const surface=landscape(seed,mask,offset,gripOffset);
  const make=p=>grow(id,b,structuredClone(p?.memory));
  const packets=[];
  function live(prior){
    const commands=[],cells=new Set(),lights=new Set();
    let stalls=0;
    const probe=challenge?exposure(challenge):null;
    const {state,stats}=roll(make(prior),prior,seed,mask&4?5:0,b,true,
      frame=>{
        const {input,position:[x,y],speed,heading,d}=frame;
        probe?.add(frame);
        if(exam&&b.aster)packets.push(structuredClone(input));
        cells.add([x,y].map(v=>Math.floor(v/.016)).join(','));
        commands.push([Math.round(speed*936),Math.round(heading*180/Math.PI)]);
        lights.add(input.light);
        if(speed&&d<.0004)stalls++;
      },exam?60:180,false,null,{position,surface,challenge});
    const row={mask,places:cells.size,stalls,lightLevels:lights.size,commands:hash(commands)};
    if(probe)Object.assign(row,{challenge,exposure:probe.report()});
    if(exam)return row;
    const a=stats.audit;
    return {state,row:{...row,slip:a.terrain.slipping,grade:a.terrain.peakGrade,
      writes:stats.writes,placeSamples:a.placeSamples,changed:a.changed,
      replayed:a.rest?.replayed.length??(a.cycle?a.cycle.deep.length+a.cycle.rem.length:0)}};
  }
  if(!exam)return live(priors[0]);
  if(!b.aster)return priors.map(live);
  // Only the standard fork drives the common future packet stream.
  live(priors[0]);
  assert.equal(packets.length,60);
  return priors.map(p=>{
    const brain=make(p);
    assert.deepEqual(brain.save(),p.memory);
    const errors=packets.map(packet=>brain.sense(structuredClone(packet)).aster.error);
    assert(errors.every(Number.isFinite));
    return {rms:Math.sqrt(errors.reduce((a,v)=>a+v,0)/errors.length),packets:hash(packets)};
  });
}

// External exposure tests. Never return the counters to the volume.
export function exposure(challenge){
  const labels={
    crosswind:['positive x pushes','negative x pushes'],
    gusts:['gust steps','calm steps'],
    drag:['moving steps under drag','powered steps under drag'],
    patches:['moving steps under drag','moving steps on clear ground'],
    blackout:['dark steps','lit steps after return'],
    reversal:['forward lamp steps','reverse lamp steps'],
    pressure:['contact steps during push','unforced steps after contact']
  };
  assert(Object.hasOwn(labels,challenge),'unknown dream challenge');
  const [firstLabel,secondLabel]=labels[challenge];
  let first=0,second=0,k=0,last=null;
  return {
    add({input,surfaceDrag,surfaceAcceleration,lampPhase,contact,speed}){
      const moving=Math.hypot(...input.velocity)>1e-8;
      const x=surfaceAcceleration[0];
      switch(challenge){
        case 'crosswind': first+=x>0;second+=x<0;break;
        case 'gusts': first+=Math.hypot(...surfaceAcceleration)>0;second+=Math.hypot(...surfaceAcceleration)===0;break;
        case 'drag': first+=moving&&surfaceDrag>0;second+=speed>0&&surfaceDrag>0;break;
        case 'patches': first+=moving&&surfaceDrag>0;second+=moving&&surfaceDrag===0;break;
        case 'blackout': first+=input.light===0;second+=k>=120&&input.light>0;break;
        case 'reversal':
          if(last!==null){first+=lampPhase>last;second+=lampPhase<last;}
          last=lampPhase;break;
        case 'pressure': first+=contact&&x<0;second+=first>0&&x===0;break;
      }
      k++;
    },
    report:()=>({first,second,firstLabel,secondLabel,passed:first>0&&second>0})
  };
}
