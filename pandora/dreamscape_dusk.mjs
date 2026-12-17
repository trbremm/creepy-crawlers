import {roll} from './dreamscape.mjs';
import {rest} from './dreamscape_health.mjs';
import assert from 'node:assert/strict';
import {isDeepStrictEqual as same} from 'node:util';
import {createHash} from 'node:crypto';

const cmd=o=>[Math.min(20,Math.round(o.speed*936)),Math.round(o.heading*180/Math.PI)];
const cell=p=>p.map(x=>Math.floor(x/.04)).join(',');
const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');

export function round(grow,{boards:{lumen:board},prior,terrain,seed,corners=false}){
  assert.equal(prior.tick,900);
  function fork(clear){
    const copy=structuredClone(prior);
    if(clear)copy.memory.inquiry.sites={};
    return {copy,brain:grow('lumen',board,copy.memory)};
  }
  if(corners){
    // Separate physical relocation after the last observation. Inherit
    // momentum, angular velocity, sensor history and the same incoming packet.
    function test(position,arm){
      const {copy,brain}=fork(arm==='cleared');
      copy.sample.position=position;
      let first=null,ticks=0,contacts=0;
      const motor=arm==='passive'?{...brain,sense(p){return {...brain.sense(p),speed:0};}}:brain;
      roll(motor,copy,seed,5,board,terrain,({position:[x,y],contact})=>{
        ticks++;
        if(contact)contacts++;
        if(Math.min(x,y,.30-x,.23-y)>=.046)first??=ticks;
      },60);
      return {first,contacts};
    }
    return [[.036,.036],[.036,.194],[.264,.036],[.264,.194]].map(p=>
      Object.fromEntries(['intact','cleared','passive'].map(arm=>[arm,test(p,arm)])));
  }
  const packets=[],commands=[];
  function live(clear){
    const {copy,brain}=fork(clear);
    const seen=new Set([cell(copy.sample.position)]);
    let prev=cell(copy.sample.position),revisits=0,interest=0,contactTicks=0;
    let blocked=false,episodes=0,escapes=0;
    const run=roll(brain,copy,seed,5,board,terrain,({input,intent,position,speed,contact})=>{
      if(!clear){packets.push(structuredClone(input));commands.push(cmd(intent));}
      const key=cell(position);
      if(key!==prev&&seen.has(key))revisits++;
      seen.add(key);prev=key;
      interest+=intent.inquiry.interest;
      if(contact&&speed>0){
        contactTicks++;
        if(!blocked){episodes++;blocked=true;}
      }
      const [x,y]=position;
      if(blocked&&Math.min(x,y,.30-x,.23-y)>=.046){escapes++;blocked=false;}
    });
    const {distance,stalled,audit}=run.stats;
    return {memory:run.state.memory,stats:{interest:interest/180,newCells:seen.size-1,
      revisits,contactTicks,episodes,escapes,stalled,distance,rest:audit.rest.mapChanged}};
  }
  const intact=live(false);
  function replay(clear,levelZ=false){
    const {brain}=fork(clear);
    let interest=0,changed=0,first=null;
    packets.forEach((p,k)=>{
      const q=structuredClone(p);
      if(levelZ)q.ports.accelerometer[2]=1;
      const o=brain.sense(q);
      interest+=o.inquiry.interest;
      if(!same(cmd(o),commands[k])){changed++;first??=k;}
    });
    const {after}=rest(brain,brain.save());
    if(!clear&&!levelZ)assert.deepEqual(after,intact.memory);
    return {interest:interest/180,changed,first,
      sitesChanged:!same(after.inquiry.sites,intact.memory.inquiry.sites)};
  }
  const control=replay(false),cleared=replay(true),levelZ=replay(false,true);
  const free=live(true);
  return {seed,terrain,sites:Object.keys(prior.memory.inquiry.sites).length,
    packets:hash(packets),matched:{control,cleared,levelZ},free:{intact:intact.stats,cleared:free.stats}};
}
