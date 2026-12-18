import {roll} from './dreamscape.mjs';
import {terrainTwin} from './dreamscape_terrain.mjs';
import {createTwin} from '../docs/sphero/twin.mjs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';

const hash=v=>createHash('sha256').update(JSON.stringify(v)).digest('hex');
const cmd=o=>[Math.min(20,Math.round(o.speed*936)),Math.round(o.heading*180/Math.PI)];
const corners=[[.036,.036],[.036,.194],[.264,.036],[.264,.194]];

export function round(grow,{boards,seed,terrain,prior}){
  if(!prior){
    return Object.fromEntries(Object.entries(boards).map(([id,b])=>{
      const r=roll(grow(id,b),null,seed,0,b,terrain);
      assert.equal(r.stats.audit.placeSamples,180);
      if(id==='aurora')assert(Object.keys(r.state.memory.trail.sites).length>1);
      return [id,r.state];
    }));
  }
  const results={};
  for(const name of ['aurora','lumen_release','lumen','passive']){
    const passive=name==='passive',id=passive?'lumen':name,b=boards[id];
    const start=prior[id],packets=[],commands=[];
    const make=()=>{
      const brain=grow(id,b,structuredClone(start.memory));
      return passive?{...brain,sense(p){return {...brain.sense(p),speed:0};}}:brain;
    };
    const seen=new Set();
    let stalls=0,effort=0,previous,revisits=0;
    const run=roll(make(),structuredClone(start),seed+1,5,b,terrain,({input,intent,position,speed,d})=>{
      const k=position.map(z=>Math.floor(z/.016)).join(',');
      if(k!==previous&&seen.has(k))revisits++;
      seen.add(k);previous=k;
      effort+=Math.round(speed*936);
      if(speed&&d<.0004)stalls++;
      packets.push(structuredClone(input));
      commands.push(cmd(intent));
    });
    const row=results[name]={places:seen.size,revisits,stalls,effort,distance:run.stats.distance,
      samples:run.stats.audit.placeSamples,replays:run.stats.audit.rest.replayed.length,
      commands:hash(commands),end:hash(run.state)};
    if(id==='aurora'){
      row.sites=Object.keys(run.state.memory.trail.sites).length;
      const probe=cut=>{
        const brain=grow(id,b,structuredClone(start.memory));
        return packets.map(p=>cmd(brain.sense(structuredClone(p),cut)));
      };
      assert.deepEqual(probe({}),commands);
      const muted=probe({muteTrail:true});
      const stripped=structuredClone(start.memory);
      delete stripped.trail;
      const release=grow('lumen_release',boards.lumen_release,stripped);
      assert.deepEqual(muted,packets.map(p=>cmd(release.sense(structuredClone(p)))));
      const changed=seq=>seq.filter((c,i)=>c.some((v,j)=>v!==commands[i][j])).length;
      row.muted=changed(muted);
      row.reversed=changed(probe({reverseTrail:true}));
    }
    // Same physical state for every arm. Retain the first room's brain.
    row.escape=corners.map(position=>{
      const options={seed:seed+1,start:position.slice(),parameters:{width:.30,height:.23}};
      const world=terrain?terrainTwin(options):createTwin(options);
      const fork={...structuredClone(start),sample:world.observe(),applied:[0,0]};
      let first=null,t=0;
      roll(make(),fork,seed+1,5,b,terrain,({position:[x,y]})=>{
        t++;
        if(Math.min(x,y,.30-x,.23-y)>=.046)first??=t;
      },60);
      return first;
    });
  }
  return results;
}
