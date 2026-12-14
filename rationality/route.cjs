'use strict';
// Handwritten routing experiment. A slot identifies a direction, never a lamp.
const assert=require('node:assert/strict');
const {weights,rad}=require('./viewpoint.cjs');
const {trace,matches,predict,experiment}=require('./turn.cjs');
const {reader}=require('../fly/rhythm_handoff/bearing/sensor.cjs');
const detect=require('../fly/rhythm_handoff/vision_check/tied.cjs');
const edges=[20,80,220,280,420,480,620,680,820,880];

function router(seed,mode){
  const locate=reader(weights[seed-1]), rise=detect(seed);
  const clock=require('../fly/rhythm_handoff/school/s'+seed+'.cjs');
  const slots=[];
  let past=null;
  return (ring,rate)=>{
    for(const slot of slots) if(mode==='relative') slot.angle=predict(slot.angle,.001*rate);
    const pulse=past!==null && rise(past,ring);
    const arrow=past && locate(past,ring);
    past=ring.slice();
    let chosen=null, status='dark';
    if(pulse){
      const theta=Math.atan2(arrow[1],arrow[0]);
      const angle=mode==='column'?Math.round(theta/(30*rad))*30*rad:theta;
      const candidates=slots.filter(s=>mode==='shared'||matches(s.angle,angle));
      if(candidates.length>1) status='ambiguous';
      else if(candidates.length===1){
        status='compatible';
        chosen=candidates[0];
        chosen.angle=angle;
      }else if(slots.length<12){
        status='new';
        chosen={angle,step:clock()};
        slots.push(chosen);
      }else status='full';
    }
    let level=0;
    for(const s of slots){
      const y=s.step({pulse:s===chosen,dt:.001});
      if(s===chosen) level=y;
    }
    return {level,status,index:slots.indexOf(chosen)};
  };
}

function movie(pattern,rates,seed,mode){
  const read=router(seed,mode);
  const pulses=[];
  for(let t=0;t<=880;t++){
    const ring=Array(12).fill(.05);
    const i=edges.findIndex(t0=>t>=t0 && t<t0+14);
    if(i>=0 && pattern[i]!=null) ring[(pattern[i]+12)%12]+=.65;
    const r=read(ring,rates[t-835]??0);
    if(r.status!=='dark') pulses.push({t,...r});
  }
  return pulses;
}

const modes=['shared','column','relative'];
function compare(seed,side){
  const last=x=>edges.map(t=>t===880?x:0);
  const rates=trace(-side*experiment().result[0].command).rates;
  const rows={};
  for(const mode of modes){
    const play=(pattern,r=[])=>movie(pattern,r,seed,mode);
    const stranger=play(last(side)), returning=play(last(side),rates);
    const alternating=play(edges.map((_,i)=>side*(i%2?2:-2)));
    const same=play(last(0));
    const alone=play(edges.map(t=>t===880?side:null));
    for(const run of [stranger,returning,alternating,same])
      assert.deepEqual(run.map(p=>p.t),edges);
    rows[mode]={stranger:stranger.at(-1),returning:returning.at(-1),
                alternating:alternating.map(r=>r.index),
                maxAlternating:Math.max(...alternating.map(r=>r.level)),same:same.at(-1),
                isolated:alone.at(-1).level};
    const r=rows[mode];
    assert.equal(r.stranger.index,mode==='shared'?0:1);
    assert.equal(r.returning.index,mode==='column'?1:0);
    assert.equal(r.stranger.level,mode==='shared'?r.same.level:r.isolated);
    assert.equal(r.returning.level,mode==='column'?r.isolated:r.same.level);
    assert.ok(r.same.level>=.8 && r.isolated<=.2);
    assert.equal(r.maxAlternating>=.8,mode==='shared');
    assert.deepEqual(stranger,play(last(side)));
  }
  return rows;
}
module.exports={router,edges};
if(require.main===module){
const results=[];
for(const seed of [1,2,3]) for(const side of [-1,1]) results.push({seed,side,rows:compare(seed,side)});
console.log(JSON.stringify(results,null,2));
}
