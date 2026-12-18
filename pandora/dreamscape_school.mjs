import {roll} from './dreamscape.mjs';
import {grip,relief} from './dreamscape_terrain.mjs';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';

export function landscape(seed,mask,offset,gripOffset=offset){
  assert(Number.isSafeInteger(seed)&&Number.isInteger(mask)&&mask>=0&&mask<=7);
  assert(Array.isArray(offset)&&offset.length===2&&offset.every(Number.isFinite));
  const shift=([x,y])=>[x+offset[0],y+offset[1]];
  assert(Array.isArray(gripOffset)&&gripOffset.length===2&&gripOffset.every(Number.isFinite));
  const surface={height:p=>mask&1?relief(shift(p)):0,
    friction:([x,y])=>mask&2?grip([x+gripOffset[0],y+gripOffset[1]]):.32};
  return surface;
}

export function round(grow,{boards:{aurora:b},prior,seed,mask,offset,gripOffset=offset,passive=false,corner=false,practice=false}){
  const surface=landscape(seed,mask,offset,gripOffset);
  const position=(corner||practice)?[.036,.036]:[.15,.115];
  const brain=grow('aurora',b,prior?.memory);
  const body=passive?{...brain,sense(p){return {...brain.sense(p),speed:0};}}:brain;
  const cells=new Set(),commands=[];
  let stalls=0,effort=0,first=null;
  const run=roll(body,prior,seed,mask&4?5:0,b,true,({position:[x,y],speed,heading,d})=>{
    cells.add([x,y].map(v=>Math.floor(v/.016)).join(','));
    const motor=Math.round(speed*936);
    commands.push([motor,Math.round(heading*180/Math.PI)]);
    effort+=motor;
    if(motor&&d<.0004)stalls++;
    if(corner&&Math.min(x,y,.30-x,.23-y)>=.046)first??=commands.length;
  },corner?60:180,false,null,{position,surface});
  const audit=run.stats.audit;
  const row={mask,places:cells.size,stalls,effort,first,
    hash:createHash('sha256').update(JSON.stringify(commands)).digest('hex')};
  if(audit)Object.assign(row,{replayed:audit.rest.replayed.length,samples:audit.placeSamples,
    slip:audit.terrain.slipping,grade:audit.terrain.peakGrade,trail:Object.keys(run.state.memory.trail.sites).length});
  return {row,state:run.state};
}
